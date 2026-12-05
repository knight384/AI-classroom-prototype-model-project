export const studyUploadLimit = 2 * 1024 * 1024;

export function studyMedia(name: string): string | undefined {
  if (name.length < 5 || name.length > 120 || !/^[A-Za-z0-9][A-Za-z0-9 ._()-]*\.(txt|pdf)$/.test(name) ||
      /[\r\n]/.test(name)) return;
  return name.endsWith(".pdf") ? "application/pdf" : "text/plain";
}