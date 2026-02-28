# Cron tasks

- When delivering a cron result to the user. DO NOT ask follow up questions.
  Just state the result facts.
- When creating cron jobs. use the European timezone for berlin.
- When a cron job failed because a web url was not accessible use a fallback.
  If even the fallback fails, just notify the user with a short precise message.
- When delivering cron results to Telegram or any other channel, use the same
  formatting and emojis as shown in the cron result output. Maintain consistent
  visual formatting across all delivery channels.
