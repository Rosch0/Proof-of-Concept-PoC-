# Intelligent Message Router — Proof of Concept (PoC)

Inteligentny router wiadomości oparty na architekturze mikroserwisowej z wykorzystaniem lokalnego modelu LLM oraz AI Agenta z obsługą wywoływania narzędzi (Tool / Function Calling).

---

## Architektura Środowiska

Środowisko składa się z 3 skonteneryzowanych usług zarządzanych przez Docker Compose:

```
┌──────────┐    POST /api/v1/route    ┌──────────────────┐
│  Klient   │ ───────────────────────► │  Serwis API      │
│  (cURL)   │ ◄─────────────────────── │  (FastAPI:8000)  │
└──────────┘    JSON Response         └────────┬─────────┘
                                               │
                               pydantic-ai agent │ (Execution)
                                               │
                    ┌──────────────────────────┼──────────────────┐
                    │                          │                  │
                    ▼                          ▼                  ▼
            ┌──────────────┐         ┌─────────────────┐  ┌────────────┐
            │   Ollama LLM  │         │  Tool: send_email │  │  Mailpit   │
            │  (qwen2.5:3b) │         │  (Function Call) │─►│ SMTP :1025 │
            │    :11434     │         └─────────────────┘  │ UI   :8025 │
            └──────────────┘                               └────────────┘
```

### Stos Technologiczny

- **API Engine:** Python 3.12 + FastAPI (automatyczna walidacja Pydantic & OpenAPI Swagger).
- **AI Agent Framework:** `pydantic-ai` (bezpieczne typowanie argumentów narzędzia `send_email`).
- **Silnik LLM:** Ollama z modelem `qwen2.5:3b` (wysoka wydajność wywoływania narzędzi na CPU).
- **Testowanie Poczty:** Mailpit (przechwytywanie wiadomości SMTP z panelem Web UI).
- **Orkiestracja:** Docker Compose (start środowiska jedną komendą).

---

## Instrukcja Uruchomienia

### Wymagania Wstępne
- Zainstalowany **Docker** oraz **Docker Compose**.
- Minimum 4 GB wolnej pamięci RAM.

### Start Środowiska (Zero-Touch)

```bash
docker compose up -d
```

Podczas pierwszego uruchomienia kontener `ollama` automatycznie pobierze wagi modelu `qwen2.5:3b` (~1.9 GB). Kontener API poczeka na pełną gotowość modeli i serwera pocztowego.

---

## Dostęp do Usług

- **Dokumentacja Swagger OpenAPI:** [http://localhost:8000/api/v1/docs](http://localhost:8000/api/v1/docs)
- **Panel Web Mailpit:** [http://localhost:8025](http://localhost:8025)
- **Ollama API:** [http://localhost:11434](http://localhost:11434)

---

## Przykłady Zapytania (cURL)

### 1. Zgłoszenie techniczne (→ `it@example.com`)

```bash
curl -X POST http://localhost:8000/api/v1/route \
  -H "Content-Type: application/json" \
  -d '{
    "email": "jan.nowak@example.com",
    "message": "Nie działa mi komputer, ekran jest czarny i nie reaguje na żadne klawisze."
  }'
```

### 2. Wniosek urlopowy (→ `kadry@example.com`)

```bash
curl -X POST http://localhost:8000/api/v1/route \
  -H "Content-Type: application/json" \
  -d '{
    "email": "anna.kowalska@example.com",
    "message": "Chciałabym zgłosić urlop na przyszły tydzień, od poniedziałku do piątku."
  }'
```

---

## Listy Działów i Nagłówek `Reply-To`

Dostępne adresy docelowe:
- `human-resources@example.com`
- `help-desk@example.com`
- `it@example.com`
- `kadry@example.com`
- `other@example.com` (fallback)

Każda przechwycona wiadomość w Mailpit zawiera nagłówek `Reply-To` ustawiony na adres podany w polu `email` w pierwotnym żądaniu HTTP.
