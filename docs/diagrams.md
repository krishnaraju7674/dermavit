# Design diagrams (Design Review – Team IT26TSA11)

Mermaid sources for the diagrams listed in the design-review deck. They render on GitHub, in VS Code
(Markdown Preview Mermaid Support) and at https://mermaid.live.

## 1. System architecture

```mermaid
flowchart LR
  subgraph Client[React + Tailwind frontend]
    P[Patient dashboard]
    D[Doctor dashboard]
  end
  subgraph API[FastAPI backend]
    A[Auth - JWT]
    R[Prediction routes]
    AN[Analytics]
  end
  subgraph AI[AI pipeline - PyTorch]
    PRE[Preprocess - OpenCV / Albumentations]
    CL[Clinical encoder - Pandas / NumPy]
    ViT[ViT / Swin backbone - timm]
    F[Fusion head]
    H1[Disease head]
    H2[Severity head]
    X1[Grad-CAM]
    X2[SHAP]
    C[CDSS rules]
  end
  DB[(SQLite / PostgreSQL)]
  FS[(Image + heat-map storage)]
  P --> A
  D --> A
  P --> R
  D --> R
  D --> AN
  R --> PRE --> ViT --> F
  R --> CL --> F
  F --> H1
  F --> H2
  H1 --> X1
  H1 --> X2
  H1 --> C
  R --> DB
  R --> FS
```

## 2. Use case diagram

```mermaid
flowchart LR
  Pt((Patient)) --- U1[Register / Login]
  Pt --- U2[Manage profile]
  Pt --- U3[Upload lesion image]
  Pt --- U4[Enter symptoms]
  Pt --- U5[View diagnosis, severity, Grad-CAM, SHAP]
  Pt --- U6[View history and analytics]
  Dr((Doctor)) --- U1
  Dr --- U7[Review pending cases]
  Dr --- U8[Approve / modify / reject diagnosis]
  Dr --- U9[Add clinical notes]
  Dr --- U10[View health analytics]
  U3 -. include .-> U11[Run multimodal AI]
  U11 -. include .-> U12[Generate explanations + CDSS]
```

## 3. Sequence diagram

```mermaid
sequenceDiagram
  actor Patient
  participant UI as React UI
  participant API as FastAPI
  participant ML as Predictor
  participant DB as Database
  actor Doctor
  Patient->>UI: image + symptoms
  UI->>API: POST /api/predictions (JWT)
  API->>ML: predict(image, clinical)
  ML->>ML: preprocess, ViT features, fusion
  ML->>ML: Grad-CAM + SHAP + CDSS
  ML-->>API: disease, severity, explanations
  API->>DB: save prediction (pending)
  API-->>UI: result
  Doctor->>UI: open pending case
  UI->>API: POST /review (approve / modify / reject)
  API->>DB: update status + notes
  Patient->>UI: view final verdict
```

## 4. Activity diagram

```mermaid
flowchart TD
  S([Start]) --> L[Login]
  L --> U[Upload image and enter symptoms]
  U --> V{Valid input?}
  V -- no --> U
  V -- yes --> PP[Preprocess image / encode symptoms]
  PP --> M[ViT + fusion -> disease and severity]
  M --> E[Grad-CAM, SHAP, CDSS]
  E --> SV[Save as pending]
  SV --> DR[Doctor reviews]
  DR --> DEC{Decision}
  DEC -- approve --> OK[Mark approved]
  DEC -- modify --> MO[Set final diagnosis]
  DEC -- reject --> RJ[Mark rejected]
  OK --> N[Patient sees final result]
  MO --> N
  RJ --> N
  N --> X([End])
```

## 5. Component diagram

```mermaid
flowchart TB
  subgraph Frontend
    Pages[Pages: Login, Dashboards, NewDiagnosis, CaseDetail]
    Charts[Charts: Recharts]
    ApiJS[api.js]
  end
  subgraph Backend
    Routers[routers: auth, predictions, analytics]
    Sec[auth.py - JWT + PBKDF2]
    ORM[SQLAlchemy models]
  end
  subgraph ML[ml package]
    Prep[preprocessing]
    Clin[clinical]
    Net[model.py MultimodalViT]
    Exp[explain.py]
    Cd[cdss.py]
    Pred[predictor.py]
  end
  Pages --> ApiJS --> Routers
  Charts --> Pages
  Routers --> Sec
  Routers --> ORM
  Routers --> Pred
  Pred --> Prep
  Pred --> Clin
  Pred --> Net
  Pred --> Exp
  Pred --> Cd
```

## 6. State diagram (a case)

```mermaid
stateDiagram-v2
  [*] --> Submitted
  Submitted --> Analysing: validate input
  Analysing --> Pending: AI result saved
  Pending --> Approved: doctor approves
  Pending --> Modified: doctor corrects diagnosis
  Pending --> Rejected: doctor rejects
  Approved --> [*]
  Modified --> [*]
  Rejected --> [*]
```

## 7. Deployment diagram

```mermaid
flowchart LR
  B[Browser] -->|HTTPS| FE[Static frontend - Vite build / Nginx]
  FE -->|REST + JWT| BE[Uvicorn + FastAPI]
  BE --> MD[(Model checkpoint best_model.pt)]
  BE --> DBs[(PostgreSQL or SQLite)]
  BE --> ST[(Uploads and heat-maps volume)]
```
