import Link from "next/link";
import { Card } from "@/components/ui/card";
import { getBackendStatus } from "@/lib/backend";

export const dynamic = "force-dynamic";

const messages = {
  connected: { title: "Connected", detail: "The classroom API responded successfully." },
  unavailable: { title: "Unavailable", detail: "Start the backend or check its configured URL, then refresh." },
  unconfigured: { title: "Configuration needed", detail: "Set BACKEND_API_URL in the web environment, then restart Next.js." },
};

export default async function Home() {
  const status = await getBackendStatus();
  const message = messages[status];

  return (
    <main className="mx-auto flex min-h-screen w-full max-w-3xl flex-col justify-center gap-10 px-6 py-16 sm:px-12">
      <header className="space-y-5">
        <h1 className="max-w-[16ch] text-4xl font-semibold tracking-tight sm:text-6xl">
          Multi-Agent Adaptive AI Classroom
        </h1>
        <p className="max-w-xl text-lg leading-relaxed text-muted-foreground">
          A classroom for short lessons, quizzes, and follow-up practice informed by past mistakes.
        </p>
        <Link href="/auth/login" className="inline-flex rounded-lg bg-red-800 px-4 py-2.5 font-semibold text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-800">Sign in</Link>
      </header>
      <Card className="space-y-3 p-6" aria-labelledby="backend-heading">
        <h2 id="backend-heading" className="text-sm font-semibold text-muted-foreground">
          Backend connection
        </h2>
        <p className="text-2xl font-semibold">{message.title}</p>
        <p className="text-muted-foreground">{message.detail}</p>
      </Card>
    </main>
  );
}
