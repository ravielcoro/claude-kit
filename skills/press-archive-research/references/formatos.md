# Formatos

## research/sources.json

```json
{
  "case": "crime-da-mala-1928",
  "sources": [
    {"id": "f1", "title": "...", "publisher": "TJSP", "url": "https://...", "type": "official",
     "date_published": null, "accessed": "2026-01-31", "opened": true}
  ],
  "facts": [
    {"id": "a1", "claim": "...", "status": "confirmed", "source_refs": ["f1"], "note": null,
     "quote": null, "quote_verified": false}
  ]
}
```

`type`: official | academic | press | encyclopedia | archive.

## Item de research/media_manifest.json

`id`, `scene_ids`, `provider`, `title`, `page_url`, `file_url`, `local_file`, `author`, `date`, `license`, `license_url`, `rights_class`, `usable_in_render`, `approved_by_user`, `people_flag`, `sha256`, `width`, `height`, `orientation`, `label`, `credit`, `ocr_text`, `fetched_at`.
