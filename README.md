# iMessage Exporter

A simple and efficient Python script to extract and export your iMessage chats directly from your Mac's local `chat.db` database.

With this script, you can easily export your entire conversation history with any contact (via phone number or email) into **JSON**, **CSV**, or **TXT** formats.

## Features

- **No external dependencies:** Uses built-in Python libraries (`sqlite3`, `os`, `sys`, `json`, `datetime`).
- **Multiple Output Formats:** Export your chats as `.json`, `.csv`, or `.txt`.
- **Automatic Timestamp Conversion:** Handles Apple's unique epoch timestamp formats (both older seconds-based and newer nanoseconds-based timestamps).
- **Flexible Contact Search:** Find messages using full numbers, partial numbers, or email addresses associated with iMessage.
- **Attachment Handling:** Gracefully handles media and attachments by noting them as `[Attachment/Media/App Data]` in the exported text.

## Requirements

1. **A Mac** with the Messages app logged in and synced.
2. **Python 3** installed on your Mac.
3. **Full Disk Access** granted to your Terminal application (Terminal, iTerm2, VS Code, etc.).
   - *Why?* Apple protects the `chat.db` file for privacy reasons. Without Full Disk Access, the script will return a "Permission denied" error or an empty database error.

## Granting Full Disk Access

1. Open **System Settings** > **Privacy & Security** > **Full Disk Access**.
2. Click the `+` icon at the bottom of the list.
3. Authenticate with your fingerprint or password.
4. Select your terminal application (e.g., `Terminal`, `iTerm`, or `Visual Studio Code`).
5. Ensure the toggle next to it is turned **ON**.
6. Restart your terminal application.

## Usage

Run the script from your terminal using the following syntax:

```bash
python3 export_imessage.py <Contact_Number_or_Email> [csv/txt/json]
```

### Examples

**Export as JSON (Default):**
```bash
python3 export_imessage.py +14155552671 json
```

**Export as CSV:**
```bash
python3 export_imessage.py john.doe@apple.com csv
```

**Export as TXT:**
```bash
python3 export_imessage.py 234567890 txt
```

## Output

The script will generate a file in the same directory where you run it. The file will be named according to the contact and format, for example: `chat_export_14155552671.json`.

## Disclaimer

This project is intended for personal use to backup and export your own data.
