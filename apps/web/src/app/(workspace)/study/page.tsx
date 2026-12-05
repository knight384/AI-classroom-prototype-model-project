import { StudyLibrary } from "@/components/workspace/study-library";

export default async function StudyPage({ searchParams }: PageProps<"/study">) {
  const query = await searchParams;
  const document = typeof query.document === "string" &&
    /^[\da-f]{8}(?:-[\da-f]{4}){3}-[\da-f]{12}$/i.test(query.document) ? query.document : undefined;
  const page = typeof query.page === "string" && /^(?:[1-9]|[12][0-9]|3[012])$/.test(query.page) ?
    Number(query.page) : 1;
  return <StudyLibrary key={`${document ?? ""}:${page}`} initialDocument={document} initialPage={page} />;
}