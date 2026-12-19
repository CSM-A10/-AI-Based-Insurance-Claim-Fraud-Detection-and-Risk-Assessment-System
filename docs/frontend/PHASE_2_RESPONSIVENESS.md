# Responsiveness and accessibility

The CSS adapts at 1180, 900 and 640 px, with additional large-screen spacing at 1550 px. Desktop uses a fixed sidebar and bounded content region. Tablet and mobile use a collapsible sidebar with a backdrop, focus cycling, Escape dismissal and focus restoration. The dashboard switches KPI cards from four columns to two and content panels to a single column. The claim workflow switches from a vertical step rail to a compact horizontal step list.

Tables keep horizontal scrolling inside positioned containers. This also prevents absolutely positioned screen-reader labels from extending the document width. Charts fill bounded containers, model metadata wraps, and dialog content has a viewport-relative height and scrolling. Forms have one column on small screens. Controls remain keyboard-operable and essential actions use at least 44 px touch targets.

The test suite checks authenticated routes at 375 and 768 px, the login/mobile dashboard at 390 px, and an interactive desktop scene at 1440 px. The actual final test report records the executed results. Screenshot evidence includes a real API-backed synthetic-user desktop dashboard and the mobile no-WebGL fallback.

The interface includes semantic headings/tables, field labels, visible focus rings, skip navigation, text risk labels, loading status and alert errors. Native dialogs support focus containment. Charts have textual summaries and exact SHAP contribution details. Reduced-motion settings affect CSS, Framer Motion and automatic scene rotation. Full assistive-technology certification and physical-device GPU performance are outside this local verification and remain Phase 3 checks.
