const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

export async function apiHealth(): Promise<{ status: string }> {
  const response = await fetch(apiBaseUrl.replace("/api/v1", "/health"), { cache: "no-store" });
  if (!response.ok) throw new Error("Guardian API health check failed");
  return response.json() as Promise<{ status: string }>;
}
