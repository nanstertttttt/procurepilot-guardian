import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ProcurePilot Guardian",
  description: "Trustworthy autonomous procurement on Arc",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
