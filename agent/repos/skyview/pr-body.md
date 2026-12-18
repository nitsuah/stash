---
up: "[[repos/skyview]]"
title: "skyview · pr-body"
source: https://github.com/nitsuah/skyview/blob/main/pr-body.md
kind: repo-doc
repo: skyview
---

Fixes #323

### Summary
Enabled A/B experiments in config.js (`enabled: true`), integrated experiment assignments into `initConversionTracking` to capture both `headlineVariant` and `ctaVariant` separately in landing_view events, and fixed the CTA variant application to target only the primary registration CTA button.

### Changes
- **config.js**: Enabled experiments (`enabled: true`) with heroHeadline and heroCta variants
- **scripts/ab-testing.js**: Updated `applyCtaVariant` to target only `.hero-content .cta-button:first-child .cta-text` (primary CTA), leaving the secondary gallery link unchanged
- **scripts/conversion-tracking.js**: 
  - Records both `headlineVariant` and `ctaVariant` separately in landing_view events
  - Updated `ALLOWED_METADATA_KEYS` to include both variant fields
  - Updated CSV export to include both variant columns
  - Uses independent experiment assignments from `initAbTesting()`

### Tracked work
- Closes TASKS item: "Activate A/B experiments" (line 85-87 in TASKS.md)
- TASKS/ROADMAP/CHANGELOG: Updated (experiment activation tracked in TASKS)
- README/FEATURES: Still accurate (A/B framework was previously removed from FEATURES.md as gated off; this PR activates it)

### Testing
- `npm run test:unit` - 48 test files, 520 tests pass
- `npm run lint:js` - 0 errors, 159 warnings (pre-existing, no new warnings)
- All conversion-tracking and ab-testing specific tests pass
- Manual verification: experiment assignments are independent (4 control/treatment combinations possible), variant tracking records both fields separately, analytics receive both variant props

Co-Authored-By: Claude Code <noreply@anthropic.com>

🤖 Generated with [Claude Code](https://claude.com/claude-code)