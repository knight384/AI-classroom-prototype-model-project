import Link from "next/link";
import type { ReactNode } from "react";

import { Card } from "@/components/ui/card";

export function AuthShell({ title, children }: { title: string; children: ReactNode }) {
  return (
    <main className="grid min-h-dvh content-center justify-items-center bg-background px-5 py-12 text-foreground">
      <header className="mb-6 w-full max-w-md">
        <Link href="/" className="text-sm font-bold text-primary underline-offset-4 hover:underline">
          Adaptive AI Classroom
        </Link>
        <h1 className="mt-3 text-3xl font-bold tracking-tight sm:text-4xl">{title}</h1>
      </header>
      <Card className="w-full max-w-md border-border bg-card text-foreground shadow-sm grid gap-5 p-6 sm:p-8">
        {children}
      </Card>
    </main>
  );
}
