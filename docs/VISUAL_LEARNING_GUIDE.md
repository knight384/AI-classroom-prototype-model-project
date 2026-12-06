# Visual learning guide

Open **Visual learning** from the signed-in workspace. Pick a reviewed topic and use the step controls. The Ohm's law example includes an equation, a series circuit and a chart with a data table.

The web route is /visuals. The authenticated API accepts GET /v1/study/visuals/{topic_id}. It reads deterministic reviewed examples for electric-circuits, ohms-law and electric-power. The typed scene contract defines text, equations, graphs, process steps, timelines, vector descriptions, circuit components and geometry points. The current examples use only a subset of these forms.

The next task is owner-bound saved visual resources sourced from completed lessons or private documents, followed by whiteboard editing and the deterministic video pipeline. See the [Phase 3J report](PHASE_3J_REPORT.md).

## Saved visuals

From Visual learning, choose a reviewed topic and select **Save visual**. Select a saved item to reopen the exact scene in your private library. Delete removes the scene from the library and clears its stored snapshot. The API keeps a minimal receipt to prevent replaying the original save after deletion. Each learner can retain up to 20 active visuals and 200 total save receipts. The next source type is a completed lesson owned by the learner.
