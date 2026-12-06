export const studyUploadLimit = 2 * 1024 * 1024;

export function studyMedia(name: string): string | undefined {
  if (name.length < 5 || name.length > 120 || !/^[A-Za-z0-9][A-Za-z0-9 ._()-]*\.(txt|pdf|docx|pptx)$/.test(name) ||
      /[\r\n]/.test(name)) return;
  if (name.endsWith(".pdf")) return "application/pdf";
  if (name.endsWith(".docx")) return "application/vnd.openxmlformats-officedocument.wordprocessingml.document";
  if (name.endsWith(".pptx")) return "application/vnd.openxmlformats-officedocument.presentationml.presentation";
  return "text/plain";
}