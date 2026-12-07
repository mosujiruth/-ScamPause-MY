# ScamPause MY
### Pause. Think. Verify. Before You Act.

ScamPause MY is a scam detection and awareness platform built to help Malaysian university students recognise suspicious messages, understand common scam tactics and make safer decisions online.

We started this project because scams are becoming increasingly convincing. A message can look like it comes from a bank, a delivery company, a recruiter or even someone we know. Sometimes, people fall for these scams not because they are careless, but because they are pressured into making quick decisions.

ScamPause MY encourages users to slow down, look at the warning signs and verify a request before responding or making a payment.

## What can you do with ScamPause MY?

### 1. Smart Message Scanner
Paste a suspicious message into the scanner and let the system analyse it.

It checks for possible scam indicators, identifies suspicious tactics and provides evidence to explain why a message may be risky.

The aim is not just to give a risk result, but also to help users understand it.

### 2. Risk Assessment
Get an overall concern level based on the detected warning signs.

The system highlights potential social engineering tactics such as:
- Urgency
- Fear and threats
- Authority impersonation
- Secrecy
- Financial pressure
- Credential requests
- Unrealistic rewards

### 3. Pause Before You Pay
A practical checklist that helps users think twice before making payments or sharing sensitive information.

It includes guidance for different situations, including:
- Online purchases and marketplace transactions
- Bank and account-related messages
- Parcel delivery requests
- Job opportunities
- Prizes, rewards and investments
- Official warnings and authority impersonation

### 4. Trusted Circle
Not sure whether a message is legitimate? Prepare a second-opinion report that can be copied and shared with someone you trust.

The report includes the scan summary, potential warning signs and recommended checks without including the original scanned message.

### 5. ScamPause Challenge
Learning about scams does not have to be limited to reading warnings.

The challenge section gives users a chance to practise recognising suspicious behaviour through interactive activities.

It includes:
- **Bot Arena:** Interact with fictional characters and learn how to respond to suspicious situations.
- **AI Challenge:** Practise identifying potential scam tactics through the challenge experience.
- **Quick Quiz:** Test your scam-awareness knowledge in English and Bahasa Melayu.

## How does it work?

ScamPause MY combines message classification, social engineering tactic detection and supporting safety rules.

The general process is:

1. The user submits a message for analysis.
2. The backend processes the message.
3. The detection components examine possible scam indicators.
4. The system identifies relevant warning signs and supporting evidence.
5. A concern level and safety recommendations are returned to the frontend.

The platform also includes interactive learning features to help users understand how scams work and how to respond safely.

## Technologies Used

**Frontend**
- HTML
- CSS
- JavaScript

**Backend**
- Python
- Flask

**Machine Learning**
- SMS Spam Collection dataset
- Social engineering tactic detection model
- Scikit-learn
- Joblib

**Development and Testing**
- Visual Studio Code
- Git and GitHub
- Node.js
- Pytest

## Running the Project Locally

### Requirements
- Python installed
- Node.js installed (for frontend tests)
- Visual Studio Code
- Live Server extension

### 1. Clone the repository

```bash
git clone https://github.com/mosujiruth/-ScamPause-MY.git
cd -ScamPause-MY
```

### 2. Set up the backend

```powershell
cd backend
python -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the project dependencies:

```powershell
pip install -r requirements.txt
```

Start the Flask application using the backend entry point configured in the project. The frontend is configured to communicate with the backend at:

```text
http://127.0.0.1:5000
```

### 3. Start the frontend

Open the project folder in Visual Studio Code and launch Live Server from the project root.

Open the scanner using:

```text
http://127.0.0.1:5500/frontend/scanner.html?mock=0&api=http://127.0.0.1:5000
```

Make sure the Flask backend is running before testing features that require message analysis.

## Running the Tests

### Backend tests

From the `backend` directory:

```powershell
.\.venv\Scripts\python.exe -m pytest .\tests -v
```

### Frontend tests

From the `frontend` directory:

```powershell
node tests/test_frontend.js
node tests/test_game.js
node tests/test_pause_before_pay.js
node tests/test_quiz.js
node tests/test_trusted_circle.js
```

## Important Note

ScamPause MY is a student-developed prototype created for educational and awareness purposes.

Its automated results are not a guarantee that a message is safe or fraudulent. Users should always verify suspicious requests through independently obtained official contact details.

The Bot Arena uses fictional scenarios for defensive learning. Users should never enter real passwords, OTPs, banking details or other sensitive personal information into its simulations.

## Our Goal

We hope ScamPause MY can encourage more people, especially university students, to be aware of online scams and think carefully before taking action.

A few seconds of checking can make a big difference.

**ScamPause MY — Pause. Think. Verify.**
