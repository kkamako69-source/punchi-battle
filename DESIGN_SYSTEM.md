# Punchi Battle — design system

## Product direction

Punchi Battle is a competitive writing arena, not a generic neon landing page. The visual language should feel like a serious music-culture product: dark editorial surfaces, a confident coral signal color, warm gold for status and achievement, and strong typography.

The experience is organized around one real product shell. Visitors first see account access. Authenticated members see the arena, submissions, ranking, profile and privacy settings. The older static demonstration remains in the repository as a migration reference, but is not part of the public journey.

## Design tokens

| Role | Token | Value |
|---|---|---|
| Canvas | `--surface` | `#080d13` |
| Main surface | `--card` | `#141d27` |
| Raised surface | `--pb-app-surface-2` | `#172430` |
| Primary action | `--primary` / `--pb-app-accent` | `#ff6247` |
| Achievement / highlight | `--gold` | `#edc66f` |
| Main text | `--text` | `#f5f3ed` |
| Muted text | `--text-muted` | `#a8b3bd` |
| Borders | `--pb-app-line` | translucent cool white |

## Layout and components

- The account and member application is the only visible product shell.
- The brand bar, page title and status are grouped before the account form or member workspace.
- Member navigation stays distinct from the content region and retains its accessible labels.
- Cards use quiet surfaces and restrained borders; color is reserved for action, active state and achievement.
- Forms use explicit labels, visible focus, readable errors and minimum 44px action targets.
- Empty, pending, error and success states must remain distinct. A pending item is never presented as published or approved.
- Do not show hard-coded wins, votes or rankings as real data.

## Responsive and accessible behavior

- The member layout collapses to one column below tablet widths.
- The page must remain usable at 320px without horizontal scrolling.
- Keyboard focus is visible in gold, not only through color changes.
- Reduced-motion preferences are honored.
- The `hidden` attribute remains authoritative for inactive panels, forms and member views.

## Implementation

`assets/punchi-pro.css` is loaded after `app-shell.css` and acts as the product identity layer. Keep the existing Supabase authentication, privacy, moderation and data-loading logic separate from this layer. The old static shell is preserved in markup for migration reference, but hidden from the public rendering until it is fully retired or deliberately redesigned.

## Regression checks

The Playwright smoke test verifies that the style sheet is loaded, the active brand token is coral, the legacy demo is not visible, authentication/OTP controls still work, anonymous moderation access stays denied, and the entry experience fits 390px and 320px viewports.


## Public entry story

The signed-out entry uses an editorial hero, original Punchi typographic artwork and a three-step strip: choose an open theme, write an original punchline, then pass moderation before community voting. A dedicated public CTA opens the signup tab and focuses the username field. It must not imply that voting starts before moderation approval. Keep the invitation visible on 320px and 390px screens without adding a second navigation shell.
