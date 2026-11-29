# PulseBoard

PulseBoard is a lightweight engineering release and incident changelog hub for B2B SaaS teams.

## Core Capabilities
- **GitHub & Linear Sync**: Automatically turns merged PRs and resolved issues into customer-ready release notes.
- **Embeddable In-App Widget**: Drop-in `<script>` widget showing unread product updates inside your web app.
- **Segmented Subscriber Alerts**: Notify enterprise admins, champions, or API consumers via email, Slack, or webhook.
- **Incident Status Bridge**: Link postmortems and maintenance windows directly to your changelog feed.

## Tech Stack
- TypeScript / Next.js frontend + FastAPI webhook worker
- Postgres + Redis queue

## Target Users
- Developer-tool startups, B2B SaaS product managers, and engineering leads (10–200 employees) who ship weekly and lose expansion deals because customers never notice new features.
