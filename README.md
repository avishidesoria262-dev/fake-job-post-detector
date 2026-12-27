# Fake Job Post Detector
### Machine Learning-Based Fraudulent Job Posting Classification

A machine learning web application designed to identify potentially fraudulent job advertisements by analyzing job posting information and classifying them as genuine or fake.

---

## 1. Overview

The increasing use of online recruitment platforms has also created opportunities for fraudulent job advertisements. Such postings can mislead job seekers, collect sensitive information, and cause financial losses.

The **Fake Job Post Detector** project aims to address this challenge through a machine learning-based classification system. It processes job posting information and uses a trained classification model to predict whether a given job advertisement is potentially genuine or fraudulent.

The application integrates a machine learning model with a FastAPI backend and a web-based frontend. Docker is used to provide a consistent and portable deployment environment.

## 2. Key Features

- **Automated Classification:** Predicts whether a job posting is potentially genuine or fraudulent (`0` / `1`) with fraud probability and explainable risk/genuine signals.
- **Security Operations Dashboard:** Green Fresh UI with Structured Form, Quick Paste, and Batch CSV screening modes, plus History, Insights, Settings, and Light/Dark mode.
- **User Onboarding & Auth:** Large (`210×210px`) animated intro logo build-and-bounce splash, emerald-tinted Create Account / Sign In (`name`, `phone`, `email`, `age`) backed by SQLite, and sidebar Logout.
- **REST API:** FastAPI backend (`/predict`, `/health`, `/auth/register`, `/auth/login`, `/auth/logout`).
- **Desktop & Container Support:** Standalone Windows desktop launcher (`Launch App.bat`) and Docker deployment (`Dockerfile`).

## 3. Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Machine Learning | Scikit-learn |
| Data Processing | Pandas, NumPy |
| Backend Framework | FastAPI |
| Database | SQLite (`sqlite3`) |
| Frontend | HTML, CSS, JavaScript, Lucide Icons |
| ASGI Server | Uvicorn |
| Model Serialization | Pickle |
| Containerization | Docker |
| Version Control | Git, GitHub |
| Development Environment | VS Code, Jupyter Notebook |

## 4. Project Architecture

The application follows a simple client-server architecture.

```text


             USER
               |
               v
        Web Interface
          (HTML)
               |
               v
        FastAPI Backend
               |
               v
       Input Processing
               |
               v
     Trained ML Model
               |
               v
       Classification
               |
          +----+----+
          |         |
          v         v
        Real       Fake
          |         |
          +----+----+
               |
               v
       Prediction Result
               |
               v
        Display to User
```

## 5. Project Structure

```text
fake-job-post-detector/
│
├── app.py
├── index.html
├── logo.svg
├── desktop_app.py
├── Launch App.bat
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
├── test_model.py
├── tests/
│   └── test_app.py
│
├── fake_job_post_detector_model.pkl
├── Fake Job Post Detector.ipynb
├── plan.md
└── README.md
```

## 6. Installation and Configuration

### Prerequisites

Ensure the following tools are installed:

- Python 3.11
- Git
- Visual Studio Code (recommended)
- Docker Desktop (for containerized deployment)

### Step 1: Clone the Repository

```bash
git clone https://github.com/avishidesoria262-dev/fake-job-post-detector.git
```

### Step 2: Navigate to the Project Directory

```bash
cd fake-job-post-detector
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Start the Application

```bash
uvicorn app:app --reload
```

The application will be accessible at:

`http://127.0.0.1:8000`

FastAPI interactive API documentation:

`http://127.0.0.1:8000/docs`

### Desktop Application Mode (Windows)

Double-click **`Launch App.bat`** (or run `python desktop_app.py`) to start the backend and open the UI in a standalone desktop window without browser tabs or an address bar. Closing the window automatically stops the local server.

### Running Automated Tests

```bash
python -m unittest discover -s tests -v
```

## 7. Docker Deployment

The project supports containerization using Docker, allowing the application to run in an isolated and consistent environment.

### Build Docker Image

```bash
docker build -t fake-job-post-detector .
```

### Run Docker Container

```bash
docker run --rm -p 8000:8000 fake-job-post-detector
```

Access the application:

`http://localhost:8000`

### Verify Running Containers

```bash
docker ps
```

## 8. Machine Learning Workflow

The project follows a structured machine learning workflow:

1. **Data Collection:** Obtain a dataset containing genuine and fraudulent job postings.
2. **Data Preprocessing:** Handle missing values, clean textual information, and prepare features.
3. **Exploratory Data Analysis:** Analyze data distribution and identify relevant patterns.
4. **Feature Engineering:** Transform input data into suitable features for model training.
5. **Model Training:** Train a machine learning classification algorithm.
6. **Model Evaluation:** Evaluate model performance using classification metrics.
7. **Model Serialization:** Save the trained model for future inference.
8. **Application Integration:** Integrate the trained model with the FastAPI backend.
9. **Containerization:** Package the application and its dependencies using Docker.

## 9. Model Specifications

| Parameter | Description |
|---|---|
| Machine Learning Task | Binary Classification (`0` = Genuine, `1` = Fraudulent) |
| Model Pipeline | `ColumnTransformer` (`CountVectorizer` + `OneHotEncoder` + passthrough numeric flags) + `LogisticRegression(class_weight='balanced', max_iter=1000)` |
| Model File | `fake_job_post_detector_model.pkl` |
| Input | Combined job text (`title`, `company_profile`, `description`, `requirements`), categorical metadata, and binary flags |
| Output | Prediction (`0`/`1`), fraud probability, and top contributing risk/genuine signals |
| Test Set Performance (3,576 rows) | Accuracy: 98.35% · Precision: 80.65% · Recall: 86.71% · F1: 83.57% |
| Inference Framework | Scikit-learn `1.7.2` |

## 10. Future Enhancements

- Integration of advanced Natural Language Processing techniques.
- Improved classification through model optimization.
- Explainable AI for understanding prediction outcomes.
- Enhanced frontend with a responsive user experience.
- Cloud-based application deployment.
- Additional validation and security mechanisms.
- Automated testing and continuous integration.

## 11. Limitations

- Predictions depend on the quality and representativeness of the training dataset.
- Unseen patterns in fraudulent job advertisements may affect classification performance.
- A model prediction should not be considered definitive verification of an employer or job opportunity.

## 12. Author

**Avishi Desoria**

B.Tech – Computer Science and Engineering

Interests: Data Science | Machine Learning | Generative AI

GitHub: [Avishi Desoria](https://github.com/avishidesoria262-dev)

---

