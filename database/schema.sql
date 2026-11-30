-- PMIS Internship Recommendation Engine - PostgreSQL schema
-- The backend creates these tables automatically (SQLAlchemy). This file is the same
-- schema in plain SQL, for reference and for creating the database by hand:
--   psql -U postgres -d pmis_db -f database/schema.sql

CREATE TABLE IF NOT EXISTS users (
    id              SERIAL PRIMARY KEY,
    full_name       VARCHAR(120) NOT NULL,
    email           VARCHAR(160) NOT NULL UNIQUE,
    password_hash   VARCHAR(256) NOT NULL,
    created_at      TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS student_profiles (
    id                          SERIAL PRIMARY KEY,
    user_id                     INTEGER NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    date_of_birth               DATE,
    gender                      VARCHAR(20),
    phone                       VARCHAR(15),
    state                       VARCHAR(60),
    district                    VARCHAR(80),
    highest_qualification       VARCHAR(20),   -- class_10 | class_12 | iti | diploma | graduate | postgraduate
    degree                      VARCHAR(60),
    institute_name              VARCHAR(160),
    institute_type              VARCHAR(20) DEFAULT 'regular',
    professional_qualification  VARCHAR(20) DEFAULT 'none',
    is_final_year               BOOLEAN DEFAULT FALSE,
    in_full_time_education      BOOLEAN DEFAULT FALSE,
    is_indian_citizen           BOOLEAN DEFAULT TRUE,
    in_full_time_employment     BOOLEAN DEFAULT FALSE,
    family_income               INTEGER,
    family_govt_employee        BOOLEAN DEFAULT FALSE,
    skills                      JSON DEFAULT '[]',
    interests                   TEXT DEFAULT '',
    resume_text                 TEXT DEFAULT '',
    preferred_sectors           JSON DEFAULT '[]',
    preferred_locations         JSON DEFAULT '[]',
    willing_to_relocate         BOOLEAN DEFAULT TRUE,
    updated_at                  TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS internships (
    id                  SERIAL PRIMARY KEY,
    title               VARCHAR(160) NOT NULL,
    company             VARCHAR(160) NOT NULL,
    sector              VARCHAR(80)  NOT NULL,
    city                VARCHAR(80),
    state               VARCHAR(60),
    description         TEXT,
    required_skills     JSON DEFAULT '[]',
    preferred_skills    JSON DEFAULT '[]',
    min_qualification   VARCHAR(20) DEFAULT 'class_10',
    eligible_degrees    JSON DEFAULT '[]',
    stipend_monthly     INTEGER DEFAULT 5000,
    duration_months     INTEGER DEFAULT 12,
    seats               INTEGER DEFAULT 1,
    is_active           BOOLEAN DEFAULT TRUE,
    created_at          TIMESTAMP DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_internships_sector ON internships (sector);
CREATE INDEX IF NOT EXISTS ix_internships_state  ON internships (state);

CREATE TABLE IF NOT EXISTS applications (
    id              SERIAL PRIMARY KEY,
    user_id         INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    internship_id   INTEGER NOT NULL REFERENCES internships(id) ON DELETE CASCADE,
    status          VARCHAR(20) DEFAULT 'applied',  -- applied | shortlisted | selected | rejected | withdrawn
    match_score     DOUBLE PRECISION,
    applied_at      TIMESTAMP DEFAULT NOW(),
    CONSTRAINT uq_user_internship UNIQUE (user_id, internship_id)
);
