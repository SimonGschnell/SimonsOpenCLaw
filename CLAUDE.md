# Telegram Callback Handlers

When you receive a message starting with `callback_data: done:`, it means the user clicked a "complete task" button in Telegram. Parse the format `done:<listId>:<taskId>` and run:

```bash
gog tasks done <listId> <taskId> -a simongschnell@gmail.com
```

After running the command, reply with a short confirmation message to the user in the same chat, for example:

"✅ Task completed!"

If the gog command fails, reply with a helpful error message that includes the command output and suggest retrying.
