# Sales report automation

> **Sample project.** Built with AI assistance as a small demonstration of an automation workflow. Sample data is made up.

Reads an orders CSV, removes duplicates, cancelled orders and bad rows, then writes `report.md` (orders, revenue, top products, per-day totals) and `clean_orders.csv`. If `REPORT_WEBHOOK` is set the summary is also posted to that URL (Telegram, Slack or n8n webhook). Pure Python standard library.

    python report.py orders.csv out/
    python test_report.py

Run it daily with cron or a GitHub Actions schedule.

## License

MIT
