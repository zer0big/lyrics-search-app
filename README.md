# musicbrainz-ingest-func

Azure Functions (Python v2) ingest pipeline for MusicBrainz (e.g., `Thrash Metal`) to ADLS Gen2.

## Required environment variables

- `MUSICBRAINZ_USER_AGENT`
- `MUSICBRAINZ_TAG`
- `MUSICBRAINZ_URL_TEMPLATE`
- `ADLS_ACCOUNT_URL_DFS`
- `ADLS_ACCOUNT_URL_BLOB`
- `ADLS_FILE_SYSTEM`

Optional:
- `MUSICBRAINZ_LIMIT` (default `100`)
- `LOCK_BLOB_PATH` (default `locks/musicbrainz.lock`)
- `CHECKPOINT_PATH` (default `raw/musicbrainz/genre={tag}/checkpoint.json`)
- `TIMER_SCHEDULE` (default hourly)

## Output

- Pages: `raw/musicbrainz/genre={tag}/{YYYY}/{MM}/{DD}/page_{offset}.json`
- Manifest: `raw/musicbrainz/genre={tag}/{YYYY}/{MM}/{DD}/manifest.json`
- Checkpoint: `raw/musicbrainz/genre={tag}/checkpoint.json`

## Ops checklist (Managed Identity)

- Storage account must be ADLS Gen2 (HNS enabled).
- Function App's managed identity needs RBAC on the storage account (or container):
	- `Storage Blob Data Contributor` (write data)
	- (Optional) `Storage Blob Data Reader` (read checkpoint)
- `MUSICBRAINZ_USER_AGENT` must match: `AppName/Version ( Contact )`.

## Deploy (Azure)

Run the deployment script (creates new RG + storage + Function App, assigns RBAC, zip deploys):

```powershell
Set-Location "C:\Work\musicbrainz-ingest-func"
pwsh .\deploy.ps1 -Location koreacentral -ResourceGroup rg-musicbrainz-ingest
```
