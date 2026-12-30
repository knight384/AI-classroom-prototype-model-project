import Link from "next/link";

import { AgentLabel, LessonText } from "@/components/workspace/content";
import type { components } from "@/types/api.generated";

type Detail = components["schemas"]["LessonDetail"];
const feedbackDescriptions = {
  available: "Tracker feedback is available where the assessment found a possible misconception.",
  unavailable: "Additional feedback is unavailable. Your score is still recorded.",
  not_needed: "No additional Tracker feedback was needed for this assessment.",
  cleared: "Additional feedback was cleared.",
  pending: "Additional feedback is pending.",
};

export function AssessmentResults({ lesson }: { lesson: Detail }) {
  if (lesson.status !== "completed") return null;
  const score = lesson.score;
  const content = new Map(lesson.content?.questions.map((item) => [item.question_id, item]));
  return <section className="surface grid gap-5 p-5 sm:p-7" aria-labelledby="result-heading">
    <AgentLabel role="tracker" />
    <h2 id="result-heading" tabIndex={-1} className="text-2xl font-bold">Assessment results</h2>
    {score ? <>
      <p className="font-semibold text-primary">Verified score</p>
      <p className="text-3xl font-bold">{score.correct_count} of {score.total_count} correct
        {score.total_count > 0 && <span className="ml-3 text-lg text-muted-foreground">({Math.round(100 * score.correct_count / score.total_count)}%)</span>}
      </p>
      <p className="text-muted-foreground">{feedbackDescriptions[score.feedback_status]}</p>
      {score.observation_resolved === true && <p className="font-semibold text-[var(--success)]">Your targeted review answer resolved an earlier observation.</p>}
      {score.observation_resolved === false && lesson.content?.includes_targeted_retest && <p className="text-muted-foreground">The earlier observation remains unresolved.</p>}
      {score.questions?.length ? <ol className="grid gap-4">
        {score.questions.map((item, i) => {
          const question = content.get(item.question_id);
          const label = (choice: string) => question?.options.find((option) => option.choice === choice)?.label ?? choice;
          return <li className="grid min-w-0 gap-3 rounded-xl border border-border p-4" key={item.question_id}>
            <h3 className="font-bold">Question {i + 1} <span className={item.is_correct ? "text-[var(--success)]" : "text-[var(--warning)]"}>· {item.is_correct ? "Correct" : "Incorrect"}</span></h3>
            {question && <LessonText text={question.prompt} />}
            <dl className="grid gap-1 break-words">
              <dt className="font-semibold">Your answer</dt><dd>{label(item.selected_choice)}</dd>
              <dt className="font-semibold">Correct answer</dt><dd>{label(item.correct_choice)}</dd>
            </dl>
            {item.correction && <div><p className="font-semibold">Explanation</p><LessonText text={item.correction} /></div>}
            {item.possible_misconception && <aside className="rounded-lg bg-[var(--ai-surface)] p-4">
              <p className="font-semibold">Possible misconception</p>
              <p className="mb-2 text-sm">A tentative interpretation, separate from your grade.</p>
              <LessonText text={item.possible_misconception} />
            </aside>}
          </li>;
        })}
      </ol> : <p className="text-muted-foreground">Individual question results are unavailable.</p>}
    </> : <p className="text-muted-foreground">The classroom has no score to display for this lesson.</p>}
    <nav aria-label="Continue learning" className="flex flex-wrap gap-2">
      <Link href="/classroom" className="action">Choose another topic</Link>
      {score && score.correct_count < score.total_count && <Link className="control" href={"/classroom#topic-" + encodeURIComponent(lesson.topic_id)}>Revisit this topic</Link>}
      <Link href="/dashboard" className="control">Dashboard</Link>
    </nav>
  </section>;
}