# Visual learning guide

Open **Visual learning** from the signed-in workspace. Pick a reviewed topic and use the step controls. The Ohm's law example includes an equation, a series circuit and a chart with a data table.

The web route is /visuals. The authenticated API accepts GET /v1/study/visuals/{topic_id}. It reads deterministic reviewed examples for electric-circuits, ohms-law and electric-power. The typed scene contract defines text, equations, graphs, process steps, timelines, vector descriptions, circuit components and geometry points. The current examples use only a subset of these forms.

The workspace also accepts completed lessons and ready study documents as generation sources. See the [Phase 3J report](PHASE_3J_REPORT.md).

## Saved visuals

From Visual learning, choose a reviewed topic and select **Save visual**. Select a saved item to reopen the exact scene in your private library. Delete removes the scene from the library and clears its stored snapshot. The API keeps a minimal receipt to prevent replaying the original save after deletion. Each learner can retain up to 20 active visuals and 200 total save receipts.

## Generate a visual from your own material

Choose **Completed classroom lesson** or **Private study document** in Visual learning, select a source and optionally enter a focus. The workspace shows the persisted generation status. Open the result from the private library and follow page or slide citations when the source is a document. Cancelling a pending request or deleting its document prevents a worker from publishing it later.

Use the zoom and pan controls to inspect a scene, or focus the scroll region to pan with the keyboard. The scene remains available as labeled text and data tables. The signed storyboard endpoint derives timed descriptions, a transcript and WebVTT for a saved visual.

Educational video generation is in [future feature expansion](FUTURE_FEATURE_EXPANSION.md).

## Whiteboard annotations and motion

Each step has a plain-text annotation field for up to 500 characters. Annotations stay in the open board while you move between its steps. Switching visuals or leaving the page discards these drafts. Saving a visual saves the scene snapshot.

Use **Trace graph** to follow how the line connects its points. The graph and data table are available throughout. With reduced motion enabled, the graph stays static. Physics vectors and geometry diagrams include coordinate lists so their values are available to keyboard and screen-reader users.
