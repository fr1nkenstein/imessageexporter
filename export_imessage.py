import sqlite3
import os
import sys
import json
from datetime import datetime, timedelta

def get_apple_timestamp(apple_time):
    """
    Apple's epoch starts on Jan 1, 2001. 
    macOS versions before High Sierra used seconds, newer versions use nanoseconds.
    """
    epoch = datetime(2001, 1, 1)
    
    if apple_time > 10000000000000000:
        # It's in nanoseconds
        delta = timedelta(seconds=apple_time / 1_000_000_000)
    else:
        # It's in seconds
        delta = timedelta(seconds=apple_time)
        
    return epoch + delta

def export_chat(contact_id, output_format="txt"):
    # The default location of the iMessage database on macOS
    db_path = os.path.expanduser("~/Library/Messages/chat.db")
    
    if not os.path.exists(db_path):
        print(f"Error: Could not find chat database at {db_path}")
        print("Make sure you are running this on a Mac with iMessage logged in.")
        return

    # Check for read permissions (Full Disk Access requirement)
    if not os.access(db_path, os.R_OK):
        print(f"Error: Permission denied to read {db_path}")
        print("\n--- ACTION REQUIRED ---")
        print("You must grant 'Full Disk Access' to your Terminal.")
        print("1. Open System Settings > Privacy & Security > Full Disk Access")
        print("2. Click the '+' and add your Terminal app (or VS Code/iTerm).")
        print("3. Restart your Terminal and try again.")
        return

    try:
        # Connect to the SQLite database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Query messages for the contact
        query = """
            SELECT 
                m.is_from_me, 
                m.text, 
                m.date,
                h.id 
            FROM message m
            LEFT JOIN handle h ON m.handle_id = h.ROWID
            WHERE h.id LIKE ?
            ORDER BY m.date ASC
        """
        
        # Using wildcards to allow matching partial numbers (e.g. without country code)
        search_term = f"%{contact_id}%"
        cursor.execute(query, (search_term,))
        
        messages = cursor.fetchall()
        
        if not messages:
            print(f"No messages found for contact matching: '{contact_id}'")
            print("Tip: Try formatting the number differently (e.g., +1234567890 or just 234567890)")
            return

        # Clean string for the filename
        safe_contact = contact_id.replace('+', '').replace(' ', '').replace('@', '_')
        output_filename = f"chat_export_{safe_contact}.{output_format}"
        
        print(f"Found {len(messages)} messages. Exporting to {output_filename}...")
        
        if output_format == "json":
            json_data = []
            for is_from_me, text, date, handle_id in messages:
                if text is None:
                    text = "[Attachment/Media/App Data]"
                
                try:
                    msg_date = get_apple_timestamp(date).strftime("%Y-%m-%d %H:%M:%S")
                except Exception:
                    msg_date = "Unknown Date"
                    
                sender = "Me" if is_from_me else handle_id
                json_data.append({
                    "date": msg_date,
                    "sender": sender,
                    "text": text
                })
            
            with open(output_filename, "w", encoding="utf-8") as f:
                json.dump(json_data, f, indent=4, ensure_ascii=False)
                
        else:
            with open(output_filename, "w", encoding="utf-8") as f:
                # Write CSV Header if needed
                if output_format == "csv":
                    f.write('"Date","Sender","Message"\n')

                for is_from_me, text, date, handle_id in messages:
                    # Handle attachments / invisible metadata messages
                    if text is None:
                        text = "[Attachment/Media/App Data]"
                    
                    # Convert Apple's timestamp format 
                    try:
                        msg_date = get_apple_timestamp(date).strftime("%Y-%m-%d %H:%M:%S")
                    except Exception:
                        msg_date = "Unknown Date"
                        
                    sender = "Me" if is_from_me else handle_id
                    
                    # Format output
                    if output_format == "txt":
                        f.write(f"[{msg_date}] {sender}: {text}\n")
                    elif output_format == "csv":
                        # Escape quotes for CSV
                        escaped_text = text.replace('"', '""')
                        f.write(f'"{msg_date}","{sender}","{escaped_text}"\n')

        print(f"✅ Export successfully saved to: {os.path.abspath(output_filename)}")
        
    except sqlite3.OperationalError as e:
        print(f"Database error: {e}")
        print("This usually happens if your terminal application doesn't have Full Disk Access.")
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python export_imessage.py <Contact_Number_or_Email> [csv/txt/json]")
        print("Example 1: python export_imessage.py +14155552671 json")
        print("Example 2: python export_imessage.py john.doe@apple.com csv")
    else:
        contact = sys.argv[1]
        fmt = sys.argv[2].lower() if len(sys.argv) > 2 else "json"
        
        if fmt not in ["csv", "txt", "json"]:
            print("Unsupported format. Defaulting to json.")
            fmt = "json"
            
        export_chat(contact, fmt)
