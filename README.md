<div align="center">
  <h1>Forensic Timeline Consistency and Evidence Constraint Analyzer</h1>
  <p><strong>A local evidence management and explainable timeline analysis workspace</strong></p>
  <p>Python · Flask · SQLite · NetworkX</p>
  <p>
    <a href="#quick-start">Quick Start</a> ·
    <a href="#core-features">Features</a> ·
    <a href="#live-demonstration">Live Demo</a> ·
    <a href="#screenshots">Screenshots</a> ·
    <a href="#testing-and-evaluation">Testing</a>
  </p>
  <p><strong>Namitha Meda Boyina</strong><br>
</div>

---

![Forensic Timeline Analyzer dashboard](docs/screenshots/dashboard.png)

## Project overview

Forensic evidence often arrives as separate records with different timestamps, durations, locations and sources. Reviewing those records manually can make it difficult to establish a consistent sequence of events or identify contradictions between related evidence.

The **Forensic Timeline Consistency and Evidence Constraint Analyzer** brings these records into a single browser-based workspace. Users can organize evidence, define relationships between events, check the timeline against explicit rules, review conflicts and preserve analysis results for later examination.

The project combines deterministic constraint checking with graph-based event ordering. It explains why a rule has been violated and presents candidate event sequences without automatically changing the original evidence.

### Objectives and benefits

- Keep evidence events and related constraints organized in a persistent local database.
- Detect temporal, duration, location-label and circular-ordering conflicts.
- Support uncertain timestamps through optional estimated time bounds.
- Make analysis results understandable, reproducible and easy to review.
- Exchange structured evidence and analysis results using portable CSV and JSON files.

### Intended users

| User | Main purpose |
| --- | --- |
| Forensic analysts and investigators | Organize event records and identify inconsistencies requiring further review. |
| Digital evidence researchers | Explore relationships and evaluate controlled event reconstruction scenarios. |
| Students and educators | Demonstrate temporal reasoning, graph algorithms and evidence analysis with synthetic data. |

> **Scope:** This is an academic research prototype for computational consistency checking. It does not determine guilt or innocence, verify evidence authenticity, or replace professional investigative judgment.

## Core features

| Feature | What it provides |
| --- | --- |
| Investigation dashboard | Evidence and constraint counts, latest analysis status, shortcuts and built-in demonstrations. |
| Evidence event management | Add, view, edit and delete records with descriptions, start/end times, durations, locations and source types. |
| Timestamp validation | Reject malformed or reversed times, invalid bounds and negative or non-finite durations. |
| Estimated time ranges | Record optional earliest/latest start and end times without discarding the recorded timestamps. |
| Temporal constraints | Define `BEFORE` relationships between saved events. |
| Location constraints | Define `SAME_LOCATION` and `DIFFERENT_LOCATION` relationships using entered location labels. |
| Conflict detection | Report violated rules, duration discrepancies and directed ordering cycles with explanations. |
| Candidate event orders | Generate up to five graph-based event orders for supported consistent scenarios. |
| Timeline Explorer | Display evidence chronologically by recorded start time. |
| Analysis history | Reopen saved runs and review the event, constraint, conflict and candidate-order snapshots used at analysis time. |
| Import and export | Import and export evidence as CSV/JSON; download individual analysis reports as CSV/JSON. |
| NIBRS transformation | Map selected NIBRS-format CSV columns to the internal evidence-event structure. |
| Persistent storage | Store evidence, rules and analysis results in SQLite across application restarts. |

## Technical approach

The analysis engine uses explicit rules and a directed event relationship graph. Events become graph nodes, while `BEFORE` relationships become directed edges. NetworkX checks the graph for cycles and enumerates candidate topological orders.

| Check | Implemented logic |
| --- | --- |
| Event ordering | The latest possible end of A must be at or before the earliest possible start of B. Recorded timestamps are used when those bounds are absent. |
| Duration | Flag a discrepancy when the absolute difference between recorded duration and elapsed timestamp duration exceeds one minute. |
| Same location | Compare normalized location labels and require equality. |
| Different location | Compare normalized location labels and require inequality. |
| Circular ordering | Detect cycles in the directed BEFORE graph. |
| Candidate ordering | For consistent inputs of at most 100 events, enumerate at most five orders respecting BEFORE rules and recorded start-time precedence. |

An analysis returns **CONSISTENT**, **INCONSISTENT**, or **NO DATA**. A consistent result means the supported checks found no violation; it is not independent proof of what occurred. The conservative time-bound check flags uncertainty that prevents guaranteed ordering, rather than solving all possible timestamp assignments.

The distinctive part of the project is the combination of explainable rules, graph-based ordering, estimated time bounds and historical analysis snapshots in one workspace. The current implementation does **not** use a trained AI or ML model. The ML classifier module is a placeholder for future development.

## Architecture

The application follows a layered, local client–server architecture. Flask handles browser requests, Python modules validate and process data, NetworkX supports graph analysis, and SQLite stores records and results.

```mermaid
flowchart TD
    U["User / Web browser"] <--> P["Presentation: HTML, CSS, Jinja, JavaScript"]
    P <--> R["Flask routes"]
    R <--> S["Application services and event validation"]
    R --> A["Timeline analysis engine"]
    S <--> D[("SQLite database")]
    S <--> I["CSV / JSON and NIBRS processing"]
    A --> G["NetworkX graph algorithms"]
    A --> T["Temporal, duration and location checks"]
    G --> O["Conflict results and candidate orders"]
    T --> O
    O --> S
    O --> R
```

### Technology stack

| Layer | Technology |
| --- | --- |
| Programming language | Python 3 |
| Web framework | Flask 3.x |
| Presentation | HTML5, CSS, Jinja templates, lightweight JavaScript |
| Database | SQLite through Python's built-in `sqlite3` |
| Graph processing | NetworkX 3.x |
| Data interchange | CSV, JSON |
| Automated testing | pytest 8.x |
| Development and version control | Visual Studio Code, Git, GitHub |
| Deployment | Local Flask web application on a desktop or laptop |

No external API key, cloud account or separate database installation is required for local execution.

## Quick start

### 1. Prerequisites

- A Windows, macOS or Linux computer with a modern web browser.
- Python 3.13 recommended; Python 3.12 is also a reasonable setup choice. Install Python from [python.org](https://www.python.org/downloads/) if necessary.
- [Git](https://git-scm.com/downloads) for cloning, or download the repository as a ZIP.
- [Visual Studio Code](https://code.visualstudio.com/) is recommended for development.

Use a fresh virtual environment rather than copying an existing `.venv` from another computer. The released dependencies are listed in `requirements.txt`.

### 2. Download the project

Clone the GitHub repository:

```bash
git clone https://github.com/nmedaboyina-netizen/FA26_Medaboyina_Namitha_COMP_699_A.git
cd FA26_Medaboyina_Namitha_COMP_699_A
```

Alternatively, open the [GitHub repository](https://github.com/nmedaboyina-netizen/FA26_Medaboyina_Namitha_COMP_699_A), select **Code → Download ZIP**, and extract it.

Open the project folder in VS Code using **File → Open Folder**. Choose the folder containing both `app.py` and `requirements.txt` (if the repository has an outer folder, open its application subfolder).

Open **Terminal → New Terminal** in VS Code. On Windows, choose PowerShell.

### 3. Install and run on Windows (PowerShell)

Check installed Python versions and verify the entry point:

```powershell
py -0p
Get-ChildItem app.py, requirements.txt
```

Create a new virtual environment, install dependencies, and start the application:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

If using Python 3.12, replace `py -3.13` with `py -3.12`. These commands call the virtual environment's interpreter directly, so activation and PowerShell execution-policy changes are not required.

<details>
<summary>Optional: activate the virtual environment</summary>

```powershell
.\.venv\Scripts\Activate.ps1
python app.py
```

If activation is blocked, use the direct interpreter commands above instead.

</details>

### 4. Install and run on macOS or Linux

From the application folder, using a compatible installed Python 3 interpreter:

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python app.py
```

### 5. Open the application

Visit **[http://127.0.0.1:5000/](http://127.0.0.1:5000/)** in a browser.

The Flask server must remain running in the terminal while using the application. Press **Ctrl+C** in the terminal to stop it.

The application creates and initializes the SQLite database automatically:

```text
instance/forensic_timeline.db
```

Evidence and saved analyses remain in the database after the server stops.

### Troubleshooting

| Issue | Resolution |
| --- | --- |
| Python launcher or command not found | Install Python, reopen VS Code and check `py -0p` (Windows) or `python3 --version`. |
| A copied virtual environment references a missing executable | Create a fresh environment with a different name, for example `py -3.13 -m venv .venv_fresh`, and use its interpreter for all install/run commands. |
| Cannot open `app.py` | Confirm the current terminal folder contains `app.py` and `requirements.txt`; navigate to the application root. |
| ModuleNotFoundError | Install dependencies using the same environment's Python interpreter that starts the app. |
| PowerShell activation blocked | Run `.\.venv\Scripts\python.exe app.py` directly after installing dependencies. |
| Browser cannot connect | Confirm the terminal server is running and use the local address printed by Flask. |
| Port 5000 already in use | Stop the existing server, or run `python -m flask --app app run --host 127.0.0.1 --port 5001` using the virtual environment's Python and visit port 5001. |
| Demo buttons not visible | The built-in demo loader requires an empty evidence table. Use a fresh local demo database or add synthetic events manually. Do not delete a database containing needed records. |

## User guide

| Screen | Main actions |
| --- | --- |
| Dashboard | View workspace status, load a demo, run timeline analysis. |
| Evidence Events | Add, edit or delete evidence records. |
| Timeline Explorer | Inspect the chronological sequence of recorded events. |
| Constraints | Create or remove BEFORE and location rules. |
| Analysis Results | Review status, conflict explanations, candidate sequences and report downloads. |
| Analysis History | Reopen previously saved analysis runs. |
| Import / Export | Import structured CSV/JSON, map NIBRS records, and download evidence. |

### Evidence entry

Select **Evidence Events → Add evidence event**. Enter the description, recorded start and end, location, duration in minutes and source type. Optional estimated start/end bounds must contain their respective recorded timestamps. Use a common local time basis without timezone offsets.

Select **Save event**, then use **Constraints** to define relationships between saved records. Return to the Dashboard and select **Run timeline analysis**. Review the findings and export the report if needed.

## Live demonstration

Use synthetic records only. The following workflow can be completed in a few minutes.

### Scenario 1 — Consistent timeline

1. Start the application with an empty database.
2. On the Dashboard, choose **Load sample demonstration data**.
3. Verify that three events and two BEFORE constraints were created.
4. Select **Run timeline analysis**.

Expected result: **CONSISTENT**, zero conflicts, and a candidate chronological order.

### Scenario 2 — Temporal conflict

1. Open **Evidence Events** and edit the second built-in sample, `Vehicle enters building`.
2. Set its start time to `2026-01-10 09:05` and end time to `2026-01-10 09:15`. Keep the duration at 10 minutes.
3. Save and run analysis again.

Expected result: **INCONSISTENT**. The first sample event ends at 09:10, after the second event begins, violating the saved BEFORE relationship.

Restore the second event to 09:20–09:30 before proceeding.

### Scenario 3 — Location and duration constraints

1. In **Constraints**, add a SAME_LOCATION rule between the first and second built-in events, which have different location labels.
2. Run analysis and confirm that a location-rule violation is reported.
3. Delete that demonstration rule. Edit the second event and change its recorded duration from 10 to 15 minutes without changing its start/end times.
4. Run analysis and confirm that the duration discrepancy is reported.
5. Restore the duration to 10 minutes and run analysis once more.

Expected result after restoration: **CONSISTENT**.

### Scenario 4 — History, persistence and reports

1. Open **Analysis History** and reopen the earlier inconsistent run.
2. Confirm that it retains the original analysis inputs and conflict details.
3. Download the analysis as CSV or JSON.
4. Open Timeline Explorer, then stop and restart the server.
5. Verify that saved evidence and analysis history remain available.

## Datasets and data exchange

### Supported evidence format

The regular import accepts CSV files and JSON arrays of event objects. Required CSV headers are shown below.

```csv
description,start_time,end_time,location,duration_minutes,source_type
Lab access recorded,2026-12-12T09:00,2026-12-12T09:05,Computer Lab,5,Observation
Workstation activity,2026-12-12T09:10,2026-12-12T09:20,Computer Lab,10,Other
```

Equivalent JSON:

```json
[
  {
    "description": "Lab access recorded",
    "start_time": "2026-12-12T09:00",
    "end_time": "2026-12-12T09:05",
    "location": "Computer Lab",
    "duration_minutes": 5,
    "source_type": "Observation"
  }
]
```

Optional fields: `source_type`, `start_earliest`, `start_latest`, `end_earliest`, `end_latest`.

Regular evidence import validates the batch before insertion. The uploaded file limit is 5 MiB. Imported events are appended to the workspace; define any needed constraints separately. Importing a previously exported evidence file does not restore analysis history or saved rules.

### Included demonstration datasets

These are synthetic examples supplied with the application, not actual investigative case records.

| File | Purpose |
| --- | --- |
| [week3_demo_events.csv](datasets/synthetic/week3_demo_events.csv) | Standard CSV import practice. |
| [week3_demo_events.json](datasets/synthetic/week3_demo_events.json) | Equivalent JSON import practice. |
| [consistent_events.json](datasets/synthetic/consistent_events.json) | Example evidence for consistent scenarios. |
| [conflicting_events.json](datasets/synthetic/conflicting_events.json) | Example evidence for conflict scenarios; add suitable constraints before analysis. |
| [nibrs_mapping_example.csv](datasets/samples/nibrs_mapping_example.csv) | Two synthetic NIBRS-format records for column mapping. |

### NIBRS dataset transformation

The National Incident-Based Reporting System (NIBRS) is a program of the FBI. This application includes a configurable CSV transformer, not a live connection to an FBI service.

Open **Import / Export → Import selected NIBRS CSV records** and choose `datasets/samples/nibrs_mapping_example.csv`. Enter these column names:

| Mapping field | Column name |
| --- | --- |
| Incident date | `IncidentDate` |
| Incident hour | `IncidentHour` |
| Offense description (optional) | `OffenseDescription` |
| Location type | `LocationType` |
| Incident ID (optional) | `IncidentID` |

Select **Transform and import mapped NIBRS rows**. For the included file, two evidence events should be imported. The converter uses identical start/end timestamps and zero recorded duration as a point-event representation; it does not infer an actual incident duration. Unmappable rows are reported and skipped. For external files, use their actual column names and review applicable data-use terms.

## Screenshots

The following images were captured from the actual application during final project testing.

### Analysis results

![Consistent analysis with event and constraint totals](docs/screenshots/analysis-results.png)

### Timeline Explorer

![Recorded evidence displayed in chronological order](docs/screenshots/timeline-explorer.png)

### NIBRS import and field mapping

![NIBRS CSV mapping form with selected column names](docs/screenshots/nibrs-import.png)

## Project structure

```text
application root/
├── app.py                       # Application entry point
├── config.py                    # Database path and secret-key configuration
├── requirements.txt             # Python dependencies
├── src/
│   ├── __init__.py              # Flask application factory
│   ├── algorithms/              # Conflict checks and alternative orders
│   ├── data_processing/         # CSV, JSON and NIBRS transformations
│   ├── database/                # SQLite connection, schema and initialization
│   ├── models/                  # Evidence-event validation
│   ├── routes/                  # Flask request handlers
│   ├── services/                # Event, constraint, graph and report operations
│   └── ml/                      # Future classification placeholder
├── templates/                   # Jinja HTML pages
├── static/                      # CSS, icons, branding and JavaScript
├── datasets/
│   ├── samples/                 # NIBRS-format mapping example
│   └── synthetic/               # Demonstration evidence files
├── tests/                       # Automated tests
├── instance/                    # Local database generated at runtime
└── docs/screenshots/            # README screenshot assets
```

### Database design

| Table | Responsibility |
| --- | --- |
| `evidence_events` | Record event details and estimated timestamp bounds. |
| `event_relationships` | Store BEFORE relationships between events. |
| `location_constraints` | Store SAME_LOCATION and DIFFERENT_LOCATION rules. |
| `analysis_runs` | Preserve analysis status, summary and serialized snapshots. |
| `analysis_conflicts` | Store conflict explanations and associated references. |

The database uses primary and foreign keys with foreign-key enforcement enabled. Initialization and supported additive migrations are handled in `src/database/db.py` using `src/database/schema.sql`.

### Main service interfaces

These are Flask browser routes rather than a separate public REST API. Form submissions are handled on the server.

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/` | Dashboard |
| GET | `/events/` | List evidence |
| GET / POST | `/events/add` | Add an event |
| GET / POST | `/events/<event_id>/edit` | Edit evidence |
| POST | `/events/<event_id>/delete` | Delete evidence |
| GET | `/events/timeline` | Timeline Explorer |
| GET | `/constraints/` | Constraint management |
| POST | `/constraints/add-before` | Create BEFORE constraint |
| POST | `/constraints/add-location` | Create location constraint |
| POST | `/analysis/run` | Execute and save analysis |
| GET | `/analysis/` | Analysis history |
| GET | `/analysis/<analysis_id>` | Saved results |
| GET | `/analysis/<analysis_id>/export` | Analysis JSON download |
| GET | `/analysis/<analysis_id>/export/csv` | Analysis CSV download |
| GET | `/data/` | Import / Export screen |
| POST | `/data/import` | Multipart CSV/JSON upload |
| POST | `/data/import-nibrs` | Multipart CSV upload with field mapping |
| GET | `/data/export/csv`, `/data/export/json` | Evidence downloads |

## Testing and evaluation

Run automated tests from the application root after installing the dependencies. The tests use isolated temporary databases.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

**macOS / Linux**

```bash
./.venv/bin/python -m pytest -v
```

### Previous final-project evaluation

| Metric | Reported result |
| --- | --- |
| Automated tests | 27 passed, 0 failed |
| Test pass rate | 100% |
| Total test-suite runtime | 3.36 seconds |
| Final integrated scenario | 7 events, 4 temporal rules, 4 location rules |
| Conflicts in the final consistent scenario | 0 |

These are the documented results from the final project evaluation, not a live GitHub CI status or a new benchmark. Runtime varies by hardware and environment.

Test coverage includes event CRUD, validation, ordering cycles, duration checks, location rules, alternative ordering, CSV/JSON exchange, NIBRS mapping and saved analysis history. Representative manual scenarios were also used to confirm the browser workflow.

## Configuration, privacy and limitations

The default application binds to `127.0.0.1` with debugging disabled. It is designed for local, single-user use; authentication, role-based access control and production-grade chain-of-custody mechanisms are not implemented.

- Use synthetic or authorized, appropriately de-identified data for demonstrations.
- Do not commit actual evidence, local SQLite databases, private exports, secrets or virtual environments to the repository.
- Set `FORENSIC_SECRET_KEY` through the environment instead of using the development default if extending the application beyond local testing.
- Back up the database before changing versions or resetting demonstrations. An evidence export alone is not a full database backup.
- Location checks compare text labels only, not coordinates, physical distance or travel feasibility.
- BEFORE is the supported temporal relationship; the application is not a general temporal-constraint solver.
- Candidate ordering is bounded and is not a prediction of the most likely real-world timeline.
- Results are based on the records and rules provided by users. They do not establish authenticity, reliability or guilt.
- Large-scale performance and production security have not been comprehensively evaluated.

## Future work

1. Extend temporal reasoning with additional relationship types and more complete uncertainty handling.
2. Add geographic and travel-time feasibility checks using validated location data.
3. Improve case separation, authentication, access control and auditability.
4. Explore optional evidence-description classification with a properly trained and evaluated ML model.
5. Evaluate larger datasets and improve analytical performance and visualization.

## Selected references

- Allen, J. F. (1983). Maintaining knowledge about temporal intervals. *Communications of the ACM, 26*(11), 832–843. https://doi.org/10.1145/182.358434
- Dechter, R., Meiri, I., & Pearl, J. (1991). Temporal constraint networks. *Artificial Intelligence, 49*(1–3), 61–95. https://doi.org/10.1016/0004-3702(91)90006-6
- Hargreaves, C., & Patterson, J. (2012). An automated timeline reconstruction approach for digital forensic investigations. *Digital Investigation, 9*, S69–S79. https://doi.org/10.1016/j.diin.2012.05.006

Technology documentation: [Python](https://docs.python.org/3/) · [Flask](https://flask.palletsprojects.com/) · [SQLite](https://www.sqlite.org/docs.html) · [NetworkX](https://networkx.org/documentation/stable/) · [pytest](https://docs.pytest.org/) · [FBI NIBRS](https://www.fbi.gov/how-we-can-help-you/more-fbi-services-and-information/ucr/nibrs)

## Author and project information

**Namitha Meda Boyina**  
Rivier University  
COMP-699-A: Professional Seminar  
Instructor: Dr. Dave Pitts  
Fall 2026

Repository: [FA26_Medaboyina_Namitha_COMP_699_A](https://github.com/nmedaboyina-netizen/FA26_Medaboyina_Namitha_COMP_699_A)

Developed as an academic software development project. No separate software license was included in the reviewed project archive; consult the repository owner before redistribution or reuse.

---

<div align="center"><strong>NMEDASOLUTIONS</strong><br>Forensic Timeline Analyzer · Evidence · Constraints · Timeline</div>
