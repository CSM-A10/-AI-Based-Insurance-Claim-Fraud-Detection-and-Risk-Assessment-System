# Design system

The presentation uses white surfaces over warm ivory, with champagne boundaries and restrained metallic gold accents. It has no dark theme or dark-mode toggle.

| Token | Value | Purpose |
|---|---|---|
| Primary gold | #C69A36 | Accents and chart marks |
| Dark gold | #88651C | Links and essential gold text |
| Champagne | #E9D9AF | Borders and secondary materials |
| Warm ivory | #FAF8F2 | Workspace background |
| White | #FFFFFF | Forms and panels |
| Charcoal | #292929 | Primary readable text |
| Muted text | #706E67 | Supporting copy |
| Divider | #E9E5DA | Table and card boundaries |

Primary buttons use charcoal text on gold. Gold is not used as the only carrier of risk meaning. Risk and workflow badges always include text labels. Semantic green and muted terracotta are reserved for status cues.

System sans-serif typography keeps forms and tables legible without a network font dependency. Georgia provides the editorial hero and result headings. Cards use 12–16 px radii, subtle shadows and consistent 18–26 px spacing. Forms use 44–46 px minimum primary control heights. Tables scroll within their own container on narrow screens. Exact technical values appear in expandable details where useful.

Reusable components include Button, Panel, Title, Badge, Pager, Loading, Empty, ErrorState, NumberTick and the semantic chart wrapper. Native dialog provides focus containment and Escape dismissal for investigation review. The mobile sidebar supports Escape, focus cycling and focus restoration. Hidden mobile navigation is removed from keyboard interaction through visibility rules.

Framer Motion handles entrances, hover lift and risk gauge transitions. Reduced-motion CSS and the MotionConfig setting suppress nonessential motion. A visible scene control pauses rotation. Errors use alerts and loading indicators use status roles. The skip link, labeled forms, visible focus rings, chart summaries and accessible table headings support keyboard and screen-reader use.
