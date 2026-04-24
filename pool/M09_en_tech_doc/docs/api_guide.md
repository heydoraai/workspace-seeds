# StreamVault API Integration Guide

## Overview

The StreamVault API provides programmatic access to our cloud-based media storage and processing platform. This guide covers the essential steps for integrating with our RESTful API, including authentication, rate limiting, available endpoints, and error handling.

## Authentication

All API requests must include a valid API key in the `Authorization` header using the Bearer token scheme:

```
Authorization: Bearer sv_live_abc123def456
```

API keys can be generated from the StreamVault Dashboard under **Settings > API Keys**. Each key is scoped to a specific project and can be assigned one of three permission levels: `read`, `write`, or `admin`. Keys are non-transferable and should be stored securely using environment variables or a secret manager. Never embed API keys directly in client-side code.

To rotate a key, generate a new one before revoking the old key. Both keys will remain valid for a 24-hour grace period during the transition.

## Rate Limits

The API enforces rate limits based on your subscription tier:

| Tier       | Requests per minute | Burst limit |
|------------|---------------------|-------------|
| Free       | 60                  | 10          |
| Pro        | 600                 | 50          |
| Enterprise | 6,000               | 200         |

When a rate limit is exceeded, the API returns a `429 Too Many Requests` response. The `Retry-After` header indicates how many seconds to wait before retrying. We recommend implementing exponential backoff in your client to handle rate limiting gracefully.

## Core Endpoints

### Media Management

- `POST /v2/media/upload` -- Upload a new media file (max 5 GB per file).
- `GET /v2/media/{id}` -- Retrieve metadata for a specific media item.
- `GET /v2/media` -- List all media items with optional filtering by `type`, `status`, and `created_after`.
- `DELETE /v2/media/{id}` -- Permanently delete a media item and all associated transcoded variants.

### Processing

- `POST /v2/jobs/transcode` -- Submit a transcoding job. Supported output formats include MP4, WebM, and HLS.
- `GET /v2/jobs/{id}` -- Check the status of a processing job. Possible states: `queued`, `processing`, `completed`, `failed`.

### Webhooks

- `POST /v2/webhooks` -- Register a webhook URL to receive event notifications.
- `GET /v2/webhooks` -- List all registered webhooks.

Events include `media.uploaded`, `job.completed`, `job.failed`, and `media.deleted`.

## Error Handling

The API uses standard HTTP status codes. All error responses follow a consistent JSON structure:

```json
{
  "error": {
    "code": "INVALID_PARAMETER",
    "message": "The 'format' field must be one of: mp4, webm, hls.",
    "request_id": "req_7f3a2b"
  }
}
```

Common error codes:

- `400 Bad Request` -- The request body is malformed or missing required fields.
- `401 Unauthorized` -- The API key is missing, invalid, or expired.
- `403 Forbidden` -- The API key does not have sufficient permissions for this operation.
- `404 Not Found` -- The requested resource does not exist.
- `429 Too Many Requests` -- Rate limit exceeded.
- `500 Internal Server Error` -- An unexpected server error occurred. Contact support if the issue persists.

Always check the `request_id` field in error responses when contacting support, as it helps our team trace the issue quickly.
