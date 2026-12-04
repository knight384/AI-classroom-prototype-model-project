import { notFound } from "next/navigation";
import { LessonReader } from "@/components/workspace/lesson-reader";

export default async function LessonPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  if (!/^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i.test(id)) notFound();
  return <LessonReader key={id} id={id} />;
}