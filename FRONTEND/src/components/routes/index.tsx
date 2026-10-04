import { createFileRoute, useNavigate } from "@tanstack/react-router";
import { useEffect, useState } from "react";
import { Dna, Lock, User, Truck } from "lucide-react";
import { Button } from "@/ui/button";
import { Input } from "@/ui/input";
import { Label } from "@/ui/label";
import { Footer } from "@/Footer";
import { getSession, login } from "@/lib/auth";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "Sign in — LogisAI Route Optimization" },
      { name: "description", content: "Secure dispatcher login for LogisAI genetic algorithm courier route optimization." },
      { property: "og:title", content: "Sign in — LogisAI Route Optimization" },
      { property: "og:description", content: "Secure dispatcher login for LogisAI genetic algorithm courier route optimization." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: LoginPage,
});

function LoginPage() {
  const nav = useNavigate();
  const [u, setU] = useState("");
  const [p, setP] = useState("");
  const [err, setErr] = useState("");
  const [submitting, setSubmitting] = useState(false);
  useEffect(() => {
    const session = getSession();
    if (session) nav({ to: session.role === "admin" ? "/dashboard" : "/courier", replace: true });
  }, [nav]);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!u.trim() || !p) return setErr("Username and password are required.");
    setSubmitting(true);
    setErr("");
    try {
      const session = await login(u.trim(), p);
      if (!session) setErr("Invalid username or password.");
      else nav({ to: session.role === "admin" ? "/dashboard" : "/courier", replace: true });
    } catch {
      setErr("Unable to reach the LogisAI API. Start the backend and try again.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen flex-col grid-bg">
      <main className="flex flex-1 items-center justify-center px-4 py-12">
        <div className="grid w-full max-w-4xl overflow-hidden panel md:grid-cols-2">
          <div className="hidden flex-col justify-between bg-secondary p-8 md:flex">
            <div className="flex items-center gap-2 text-primary"><Dna className="h-6 w-6" /><span className="text-xl font-bold">LogisAI</span></div>
            <div>
              <h1 className="text-3xl font-bold leading-tight">Genetic Algorithm Courier Route Optimization</h1>
              <p className="mt-3 text-sm text-muted-foreground">Evolve heterogeneous fleet routes across Indonesia — minimizing distance, fuel (LFCM) and hazard exposure.</p>
            </div>
            <div className="flex items-center gap-2 font-mono text-xs text-accent"><Truck className="h-4 w-4" /> Motor · Mobil Van · Truk Kargo</div>
          </div>
          <form onSubmit={submit} className="space-y-5 p-8">
            <div>
              <h2 className="text-2xl font-semibold">Sign in to LogisAI</h2>
              <p className="text-sm text-muted-foreground">Demo accounts: admin / password123, kurir01 / courier123</p>
            </div>
            <div className="space-y-2">
              <Label htmlFor="u">Username</Label>
              <div className="relative"><User className="absolute left-3 top-2.5 h-4 w-4 text-muted-foreground" /><Input id="u" className="pl-9" value={u} onChange={(e) => setU(e.target.value)} autoComplete="username" /></div>
            </div>
            <div className="space-y-2">
              <Label htmlFor="p">Password</Label>
              <div className="relative"><Lock className="absolute left-3 top-2.5 h-4 w-4 text-muted-foreground" /><Input id="p" type="password" className="pl-9" value={p} onChange={(e) => setP(e.target.value)} autoComplete="current-password" /></div>
            </div>
            {err && <p className="text-sm text-destructive">{err}</p>}
            <Button type="submit" className="w-full" disabled={submitting}>{submitting ? "Signing in..." : "Sign in"}</Button>
          </form>
        </div>
      </main>
      <Footer />
    </div>
  );
}
