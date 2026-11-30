import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "DocuRAG | Asistente documental",
  description: "Technical documentation assistant",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}