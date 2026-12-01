ALTER TABLE automation_accounts ADD COLUMN live_comp_upload_access TEXT NOT NULL DEFAULT 'none' CHECK (live_comp_upload_access IN ('none','draft','publish'));
ALTER TABLE automation_accounts ADD COLUMN live_comp_upload_seasons_json TEXT NOT NULL DEFAULT '[]';
ALTER TABLE automation_accounts ADD COLUMN live_comp_grant_version INTEGER NOT NULL DEFAULT 1;
ALTER TABLE live_comp_upload_jobs ADD COLUMN source TEXT NOT NULL DEFAULT 'admin' CHECK (source IN ('admin','automation'));
ALTER TABLE live_comp_upload_jobs ADD COLUMN automation_session_version INTEGER;
ALTER TABLE live_comp_upload_jobs ADD COLUMN automation_grant_version INTEGER;
