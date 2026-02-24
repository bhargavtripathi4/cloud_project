# Project Architecture & Design

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌───────────────────┐      HTTP       ┌──────────────────┐    │
│  │   Frontend UI     │◄─────────────►  │   API Gateway    │    │
│  │ (HTML/CSS/JS)     │                 │  (Flask Routing) │    │
│  └───────────────────┘                 └──────────────────┘    │
│         ▲                                        ▲               │
│         │ Browser                               │ REST          │
│         │ (HTTP Requests)                       │ Requests      │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                       APPLICATION LAYER                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Flask Application (app.py)                  │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │                                                          │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │  │
│  │  │  Auth Module│  │ File Module │  │ Version Mgr │    │  │
│  │  │    (auth.py)│  │             │  │             │    │  │
│  │  └─────────────┘  └─────────────┘  └─────────────┘    │  │
│  │         │              │                  │            │  │
│  │         └──────────────┴──────────────────┘            │  │
│  │                        │                               │  │
│  │                        ▼                               │  │
│  │         ┌─────────────────────────────┐               │  │
│  │         │   Storage Module            │               │  │
│  │         │   (storage.py)              │               │  │
│  │         │  - S3 Upload/Download       │               │  │
│  │         │  - Versioning               │               │  │
│  │         │  - Backup & Replication     │               │  │
│  │         └─────────────────────────────┘               │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                ┌─────────────┴─────────────┐
                │                           │
                ▼                           ▼
┌─────────────────────────┐    ┌──────────────────────────────┐
│    DATA LAYER           │    │    CLOUD STORAGE LAYER       │
├─────────────────────────┤    ├──────────────────────────────┤
│                         │    │                              │
│  ┌───────────────────┐  │    │  ┌────────────────────────┐ │
│  │   SQLite          │  │    │  │  AWS S3 (Primary)      │ │
│  │  Database         │  │    │  │  us-east-1             │ │
│  │                   │  │    │  │                        │ │
│  │  - Users          │  │    │  │  ┌──────────────────┐  │ │
│  │  - Files          │  │    │  │  │ Versioned Files  │  │ │
│  │  - Versions       │  │    │  │  │ V1, V2, V3...    │  │ │
│  │  - Backups        │  │    │  │  └──────────────────┘  │ │
│  │  - Access Logs    │  │    │  └────────────────────────┘ │
│  │                   │  │    │           │       │         │
│  │  (cloud_storage   │  │    │           │       │         │
│  │   .db)            │  │    │    ┌──────┴──┴──────┐      │ │
│  │                   │  │    │    │                │      │ │
│  └───────────────────┘  │    │  ┌─────────────────────┐   │ │
│           ▲             │    │  │ AWS S3 (Backup)    │   │ │
│           │             │    │  │ us-west-2          │   │ │
│           │             │    │  │ (Replication)      │   │ │
│           │             │    │  └─────────────────────┘   │ │
│           │             │    │           ▲                │ │
│           │             │    │           │                │ │
│   Database│             │    │           │                │ │
│  Queries  │             │    │      Cross-Region          │ │
│           │             │    │      Replication           │ │
│           └─────────────┘    │                            │ │
└─────────────────────────────────────────────────────────────┘
```

## Data Flow Diagram

### File Upload Flow

```
User
  │
  ├─► Select File
  │      │
  ├─► Upload File
  │      │
  ├─► Browser sends POST /api/files/upload
  │      │
  ├─► Flask app receives (app.py:upload_file)
  │      │
  ├─► Validate JWT Token
  │      │
  ├─► Validate File
  │      │
  ├─► Save to /tmp/ temporary directory
  │      │
  ├─► S3Storage.upload_file() called
  │      │
  ├─► Upload to Primary Bucket (us-east-1)
  │      │
  ├─► Create File Record in Database
  │      │
  ├─► Replicate to Backup Bucket (us-west-2)
  │      │
  ├─► Create Backup Copy
  │      │
  ├─► Delete /tmp/ file
  │      │
  └─► Return file_id and success response
```

### File Version Upload Flow

```
User
  │
  ├─► Click "Upload New Version"
  │      │
  ├─► Select new file
  │      │
  ├─► POST /api/files/{file_id}/upload-version
  │      │
  ├─► Validate File Ownership
  │      │
  ├─► Get Current Version (e.g., V1)
  │      │
  ├─► Backup Current Version as V1
  │      │
  ├─► Upload New File as V2
  │      │
  ├─► Update Database (version = 2)
  │      │
  ├─► Replicate New Version
  │      │
  │      NEW VERSION AVAILABLE
  │
  └─► Return success
```

## Database Schema

```sql
Users Table
┌──────────────┬─────────────┐
│ id (PK)      │ username    │
│ email        │ password_hash
│ created_at   │ updated_at  │
└──────────────┴─────────────┘
         ▲
         │ (1:N)
         │
┌──────────────────────────────────┐
│ Files Table                      │
├──────────────┬──────────────────┤
│ id (PK)      │ user_id (FK)     │
│ file_name    │ file_size        │
│ s3_key       │ version          │
│ mime_type    │ uploaded_at      │
│ is_replicated│ is_backed_up     │
└──────────────┴──────────────────┘
         │
         ├─── (1:N) ─────────────────┐
         │                           │
         ▼                           ▼
    ┌─────────────────┐      ┌──────────────────┐
    │ File_Versions   │      │ Backups Table    │
    │ Table           │      ├──────────────────┤
    ├─────────────────┤      │ id (PK)          │
    │ id (PK)         │      │ file_id (FK)     │
    │ file_id (FK)    │      │ backup_location  │
    │ version         │      │ backup_timestamp │
    │ s3_key          │      │ backup_status    │
    │ created_at      │      └──────────────────┘
    └─────────────────┘

┌──────────────────────────┐
│ Access_Logs Table        │
├──────────────────────────┤
│ id (PK)                  │
│ user_id (FK)             │
│ action (upload/download) │
│ file_id (FK)             │
│ timestamp                │
│ ip_address               │
└──────────────────────────┘
```

## Authentication Flow

```
┌─────────────────────────────────────────┐
│          Authentication Flow             │
└─────────────────────────────────────────┘

1. User Registration
   ├─ POST /api/auth/register
   ├─ Request: {username, email, password}
   ├─ Hash password with bcrypt
   ├─ Store in database
   └─ Response: User info

2. User Login
   ├─ POST /api/auth/login
   ├─ Request: {username, password}
   ├─ Retrieve user from database
   ├─ Verify password with bcrypt
   ├─ Generate JWT token
   │  ├─ Payload: {user_id, username, iat, exp}
   │  ├─ Algorithm: HS256
   │  └─ Expiration: 3600 seconds (1 hour)
   └─ Response: {token, user_info}

3. Protected Endpoint Access
   ├─ Request header: Authorization: Bearer {token}
   ├─ @token_required decorator
   ├─ Extract token from header
   ├─ Verify token signature
   ├─ Check expiration
   ├─ Decode payload
   └─ Pass user info to endpoint

4. Token Expiration
   ├─ User gets 401 Unauthorized
   ├─ Frontend triggers new login
   └─ New token issued
```

## API Request/Response Cycle

```
Client Request
    │
    ▼
Flask Routing
    │
    ├─► Check Route Exists?
    │   └─► NO? Return 404
    │
    ├─► Check Method (GET/POST/DELETE)?
    │   └─► NO? Return 405
    │
    ├─► Check @token_required?
    │   ├─► YES ─► Validate Token
    │   │   └─► Invalid? Return 401
    │   └─► NO ─► Continue
    │
    ▼
Handler Function (e.g., upload_file())
    │
    ├─► Input Validation
    │   ├─► Missing fields? Return 400
    │   └─► Invalid format? Return 400
    │
    ├─► Business Logic
    │   ├─► S3Storage operations
    │   ├─► Database operations
    │   └─► File operations
    │
    ├─► Error Handling
    │   ├─► AWS errors? Return 500
    │   ├─► DB errors? Return 500
    │   └─► Unexpected? Return 500
    │
    ▼
Response Generation
    │
    ├─► Prepare JSON response
    ├─► Set HTTP status code
    └─► Send to client
    
Client Response
    │
    ├─► Frontend receives response
    ├─► Check status code
    ├─► Update UI
    └─► Display message/result
```

## Deployment Architecture (Production)

```
┌────────────────────────────────────────────┐
│         Internet / CDN                     │
└────────────────────────────────────────────┘
              │
              ▼
┌────────────────────────────────────────────┐
│      Load Balancer (AWS ELB)               │
│      - Distribute traffic                  │
│      - SSL/TLS termination                 │
│      - Health checks                       │
└────────────────────────────────────────────┘
              │
    ┌─────────┼─────────┐
    ▼         ▼         ▼
┌────────┐ ┌────────┐ ┌────────┐
│ EC2-1  │ │ EC2-2  │ │ EC2-3  │
│ Flask  │ │ Flask  │ │ Flask  │
│App +   │ │App +   │ │App +   │
│Nginx   │ │Nginx   │ │Nginx   │
└────────┘ └────────┘ └────────┘
    │         │         │
    └─────────┼─────────┘
              │
              ▼
    ┌──────────────────────┐
    │  RDS (PostgreSQL)    │
    │  - Primary DB        │
    │  - Read replicas     │
    │  - Automated backups │
    └──────────────────────┘
              │
    ┌─────────┴─────────┐
    ▼                   ▼
┌──────────┐       ┌──────────┐
│ S3       │       │ S3       │
│ Primary  │       │ Backup   │
│ Bucket   │       │ Bucket   │
│(us-east) │       │(us-west) │
└──────────┘       └──────────┘
    (Replication)
```

---

For more information, see:
- [README.md](../README.md)
- [AWS_SETUP.md](docs/AWS_SETUP.md)
- [DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md)
