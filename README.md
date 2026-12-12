# LectureLens — AI-Powered Lecture Companion

**An AI-powered lecture companion that transforms recorded lectures into structured, timestamped, and accessible learning material through automatic speech recognition, transcript processing, and presentation slide extraction.**

---

## Table of Contents

- [Overview](#overview)
- [System Architecture](#system-architecture)
- [Detailed Workflow](#detailed-workflow)
- [Key Features](#key-features)
- [Technology Stack](#technology-stack)
- [Key Design Decisions](#key-design-decisions)
- [Project Directory Structure](#project-directory-structure)
- [Setup & Run Instructions](#setup--run-instructions)
  - [Prerequisites](#prerequisites)
  - [Database Configuration](#database-configuration)
  - [Local Development Setup](#local-development-setup)
- [API Reference](#api-reference)
- [Development Roadmap](#development-roadmap)
- [Contributing & License](#contributing--license)
- [Author](#author)

---

## Overview

Traditional lecture learning requires students to listen to explanations, follow presentation slides, understand concepts, and take notes simultaneously. This often results in missed explanations, incomplete notes, and difficulty revisiting specific topics.

LectureLens addresses this challenge by building an integrated lecture-processing system that converts recorded academic sessions into organized learning resources.

The application currently focuses on two primary processing capabilities:

1. **Audio Transcription:** Processes uploaded lecture recordings using Faster-Whisper to generate speech transcripts with segment-level timestamps. Generated transcripts are persisted in PostgreSQL for subsequent retrieval.

2. **Presentation Slide Extraction:** Processes PDF presentation files, extracts individual slides, retrieves their textual content, and generates corresponding slide images.

The long-term objective is to connect these capabilities through timestamp-based synchronization, enabling students to navigate between spoken explanations and the corresponding presentation slides.

**Project Repository:** [github.com/kavya-sakthivel-06/lecture_lens](https://github.com/kavya-sakthivel-06/lecture_lens)

---

## System Architecture

LectureLens follows a frontend-backend architecture with dedicated components for API communication, AI processing, file handling, and database persistence.

The architecture is designed to support independent processing pipelines for audio transcription and presentation extraction, with PostgreSQL maintaining persistent lecture and transcript information.

```mermaid
flowchart TB

    subgraph Client["Frontend Layer"]
        UI["Next.js / React Interface"]
        Upload["Lecture Upload"]
        Library["Lecture Library"]
        Viewer["Transcript Viewer"]
    end

    subgraph Backend["Backend Layer"]
        API["FastAPI REST API"]
        Lecture["Lecture Management"]
        Audio["Audio Processing"]
        Slide["PDF Slide Processing"]
        Transcript["Transcript Management"]
    end

    subgraph AI["AI Processing Layer"]
        Whisper["Faster-Whisper"]
        Recognition["Speech Recognition"]
        PDF["PyMuPDF"]
        Extraction["Text and Page Extraction"]
    end

    subgraph Storage["Persistence Layer"]
        DB[("PostgreSQL")]
        Files[("Local File Storage")]
    end

    UI --> Upload
    UI --> Library
    UI --> Viewer

    Upload --> API
    Library --> API
    Viewer --> API

    API --> Lecture
    API --> Audio
    API --> Slide
    API --> Transcript

    Audio --> Whisper
    Whisper --> Recognition
    Recognition --> Transcript

    Slide --> PDF
    PDF --> Extraction

    Lecture --> DB
    Transcript --> DB

    Audio --> Files
    Slide --> Files
```

### Architectural Components

| Component       | Responsibility                                                                  |
| :-------------- | :------------------------------------------------------------------------------ |
| Frontend        | Provides lecture upload, lecture management, and transcript viewing interfaces. |
| FastAPI Backend | Handles API requests, lecture management, and processing workflows.             |
| Faster-Whisper  | Performs automatic speech recognition on uploaded audio recordings.             |
| PyMuPDF         | Extracts PDF pages, slide text, and individual slide images.                    |
| PostgreSQL      | Maintains persistent lecture and transcript data.                               |
| File Storage    | Stores uploaded recordings and extracted slide assets.                          |

---

## Detailed Workflow

### 1. Lecture Upload and Transcription

The audio-processing pipeline converts recorded lecture speech into timestamped transcript segments.

```mermaid
sequenceDiagram
    autonumber

    actor User
    participant Frontend as Next.js Frontend
    participant API as FastAPI Backend
    participant Storage as File Storage
    participant AI as Faster-Whisper
    participant DB as PostgreSQL

    User->>Frontend: Upload lecture recording
    Frontend->>API: POST /lectures/upload
    API->>Storage: Save audio file
    API->>DB: Create lecture record
    DB-->>API: Return lecture ID
    API-->>Frontend: Upload confirmation

    User->>Frontend: Request transcription
    Frontend->>API: Transcription request
    API->>Storage: Retrieve audio file
    Storage-->>API: Audio data

    API->>AI: Process audio
    AI-->>API: Timestamped transcript segments

    API->>DB: Save transcript
    DB-->>API: Persistence confirmation

    API-->>Frontend: Transcription result
    Frontend-->>User: Display transcript
```

### 2. Presentation Slide Extraction

The PDF-processing pipeline extracts individual presentation pages, their textual content, and corresponding images.

```mermaid
sequenceDiagram
    autonumber

    actor User
    participant API as FastAPI Backend
    participant PDF as PyMuPDF
    participant Storage as File Storage

    User->>API: Upload PDF presentation
    API->>Storage: Store uploaded PDF
    API->>PDF: Open PDF document

    loop For each PDF page
        PDF->>PDF: Extract page text
        PDF->>PDF: Render page as image
        PDF-->>API: Extracted text and image
        API->>Storage: Save slide image
    end

    API-->>User: Extracted slide information
```

---

## Key Features

- **Lecture Upload:** Upload audio recordings through the frontend and create corresponding lecture records.
- **Lecture Management:** Maintain lecture information and retrieve previously uploaded lectures.
- **Automatic Speech Recognition:** Convert recorded speech into text using Faster-Whisper.
- **Timestamped Transcription:** Generate individual transcript segments with corresponding start and end times.
- **Transcript Persistence:** Store generated transcription data in PostgreSQL for subsequent retrieval.
- **PDF Processing:** Process presentation documents using PyMuPDF.
- **Individual Slide Extraction:** Extract PDF pages as separate slide images.
- **Slide Text Extraction:** Retrieve textual content from individual presentation pages.
- **Local Asset Storage:** Maintain uploaded audio files and extracted slide images.

---

## Technology Stack

| Category                 | Technology     | Purpose                                   |
| :----------------------- | :------------- | :---------------------------------------- |
| Frontend Framework       | Next.js        | Frontend application and page rendering   |
| UI Library               | React          | Component-based user interface            |
| Programming Language     | Python 3.11    | Backend development and AI processing     |
| Backend Framework        | FastAPI        | REST API development and request handling |
| Database                 | PostgreSQL     | Persistent lecture and transcript storage |
| ORM                      | SQLAlchemy     | Database interaction and persistence      |
| Speech Recognition       | Faster-Whisper | Automatic speech recognition              |
| Speech Recognition Model | Whisper Base   | Lecture audio transcription               |
| PDF Processing           | PyMuPDF        | PDF parsing and slide extraction          |
| Audio Processing         | FFmpeg         | Audio and media processing                |
| API Documentation        | Swagger UI     | Interactive API documentation             |
| Development Tools        | Git, VS Code   | Version control and development           |

---

## Key Design Decisions

### 1. Separation of Frontend and Backend Responsibilities

The application uses Next.js for the user interface and FastAPI for backend processing.

This separation allows frontend development and AI processing workflows to evolve independently while communicating through REST APIs.

### 2. Faster-Whisper for Speech Recognition

LectureLens uses Faster-Whisper for automatic speech recognition rather than relying on manually generated transcripts.

The transcription pipeline provides:

- Automatic speech recognition.
- Language identification.
- Segment-level transcription.
- Start and end timestamps.

The current implementation uses the Whisper Base model.

### 3. Timestamp-Based Transcript Representation

Instead of treating the entire lecture as one continuous text document, the transcription is represented as individual segments with start and end timestamps.

This provides the foundation for future functionality such as:

- Navigating to specific lecture moments.
- Linking notes to audio timestamps.
- Synchronizing spoken explanations with presentation slides.
- Generating context-aware revision material.

### 4. PostgreSQL for Persistent Storage

PostgreSQL maintains lecture and transcript information beyond individual application sessions.

Separating persistent metadata from uploaded media files also provides a foundation for managing larger lecture collections.

### 5. PyMuPDF for Presentation Processing

PyMuPDF processes PDF presentation documents.

Each page can be processed independently to retrieve textual content and generate a corresponding image. This makes individual slide information available for subsequent processing and synchronization.

### 6. Modular Processing Pipeline

Audio transcription, lecture management, database operations, and PDF processing are handled as separate backend responsibilities.

This modular structure makes it easier to extend the application with additional AI capabilities without coupling every feature to a single processing component.

---

## Project Directory Structure

```text
lecture_lens/
│
├── frontend/
│   ├── app/
│   ├── components/
│   ├── public/
│   ├── package.json
│   └── ...
│
├── backend/
│   ├── venv/
│   │
│   ├── uploads/
│   │   ├── audio/
│   │   └── slides/
│   │       └── test_pages/
│   │
│   ├── main.py
│   ├── save_transcript.py
│   ├── test_save_transcript.py
│   ├── requirements.txt
│   └── ...
│
├── LICENSE
└── README.md
```

*The directory structure illustrates the main project organization. Individual module and configuration filenames may vary as development progresses.*

---

## Setup & Run Instructions

### Prerequisites

Ensure the following tools are installed:

- **Node.js:** Version 20 or higher recommended.
- **npm:** Node Package Manager.
- **Python:** Version 3.11 or higher.
- **PostgreSQL:** A running PostgreSQL database instance.
- **FFmpeg:** Required for supported audio and video processing workflows.
- **Git:** For repository cloning and version control.

### Database Configuration

Create a PostgreSQL database:

```sql
CREATE DATABASE lecturelens_db;
```

Configure the database connection in the backend configuration using your local PostgreSQL credentials.

Ensure the PostgreSQL service is running before starting the backend.

Do not commit database credentials or other sensitive configuration values to the repository.

### Local Development Setup

#### 1. Clone the Repository

```bash
git clone https://github.com/kavya-sakthivel-06/lecture_lens.git

cd lecture_lens
```

#### 2. Configure and Run Backend

Navigate to the backend directory:

```bash
cd backend
```

Create a Python virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
venv\Scripts\activate
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

Configure the PostgreSQL connection according to the backend database configuration.

Start the FastAPI development server:

```bash
uvicorn main:app --reload
```

The backend API will be available at:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

#### 3. Configure and Run Frontend

Open a separate terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install frontend dependencies:

```bash
npm install
```

Start the Next.js development server:

```bash
npm run dev
```

The frontend application will be available at:

`http://localhost:3000`

---

## API Reference

LectureLens uses FastAPI to expose its backend functionality.

### Lecture Management

| Method | Endpoint                 | Description                                            |
| :----- | :----------------------- | :----------------------------------------------------- |
| `POST` | `/lectures/upload`       | Upload an audio recording and create a lecture record. |
| `GET`  | `/lectures/{lecture_id}` | Retrieve lecture information using its ID.             |

### API Documentation

Additional implemented endpoints and their request schemas can be explored through the automatically generated Swagger UI:

`http://127.0.0.1:8000/docs`

---

## Development Roadmap

The project is being developed incrementally, with the objective of building a complete AI-powered lecture intelligence platform.

### Completed

- [x] Next.js frontend setup
- [x] FastAPI backend setup
- [x] PostgreSQL database integration
- [x] Lecture upload functionality
- [x] Lecture record creation and retrieval
- [x] Faster-Whisper integration
- [x] Audio transcription
- [x] Timestamped transcript generation
- [x] Transcript database persistence
- [x] Transcript retrieval
- [x] PDF presentation processing
- [x] Individual slide extraction
- [x] Slide text extraction
- [x] Slide image generation

### Planned

- [ ] Live lecture recording through microphone
- [ ] Real-time speech transcription
- [ ] Audio and video lecture support
- [ ] Automatic slide-change detection
- [ ] Transcript and slide synchronization
- [ ] Timestamp-linked notes generation
- [ ] Context-aware lecture question answering
- [ ] AI-powered lecture summarization
- [ ] Automatic quiz generation
- [ ] Lecture search and semantic retrieval
- [ ] Processing performance optimization

---

## Contributing & License

LectureLens is an evolving project. Contributions, suggestions, and feedback are welcome.

For bug reports or feature requests, open an issue in the [GitHub repository](https://github.com/kavya-sakthivel-06/lecture_lens/issues).

This project is distributed under the **MIT License**. See [LICENSE](LICENSE) for more information.

---

## Author

**Kavya Sakthivel**

Integrated M.Tech – Business Analytics
Vellore Institute of Technology, Chennai

- GitHub: [@kavya-sakthivel-06](https://github.com/kavya-sakthivel-06)
- Project: [LectureLens](https://github.com/kavya-sakthivel-06/lecture_lens)

---

**LectureLens — Turning lecture recordings into structured learning experiences.**
