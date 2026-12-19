"use client";
import { useEffect, useState, createContext, useContext } from "react";
import Link from "next/link";
import dynamic from "next/dynamic";
import { usePathname, useRouter } from "next/navigation";
import {
  LayoutDashboard,
  Plus,
  ClipboardList,
  History,
  GitCompareArrows,
  Layers,
  Settings,
  ShieldCheck,
  Menu,
  ArrowUpRight,
  LogOut,
  Eye,
  EyeOff,
  ArrowRight,
} from "lucide-react";
import { MotionConfig, motion } from "framer-motion";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { api } from "@/lib/api";
import { credentials } from "@/lib/forms";
import type { User } from "@/lib/types";
import { Button, ErrorState, Loading } from "./ui";
import Scene from "./Scene";
const Dashboard = dynamic(() => import("./Screens").then((m) => m.Dashboard), {
  loading: Loading,
});
const Predictions = dynamic(
  () => import("./Screens").then((m) => m.Predictions),
  { loading: Loading },
);
const ResultScreen = dynamic(
  () => import("./Screens").then((m) => m.ResultScreen),
  { loading: Loading },
);
const ClaimDetail = dynamic(
  () => import("./Screens").then((m) => m.ClaimDetail),
  { loading: Loading },
);
const Investigations = dynamic(
  () => import("./Screens").then((m) => m.Investigations),
  { loading: Loading },
);
const Models = dynamic(() => import("./Screens").then((m) => m.Models), {
  loading: Loading,
});
const Profile = dynamic(() => import("./Screens").then((m) => m.Profile), {
  loading: Loading,
});
const ClaimForm = dynamic(() => import("./ClaimForm"), { loading: Loading });
const UserContext = createContext<User | null>(null);
export const useUser = () => useContext(UserContext)!;
const nav = [
  ["/", "Overview", LayoutDashboard],
  ["/claims/new", "New assessment", Plus],
  ["/investigations", "Investigations", ClipboardList],
  ["/predictions", "Prediction history", History],
  ["/comparison", "Model comparison", GitCompareArrows],
  ["/models", "Model information", Layers],
  ["/settings", "Account settings", Settings],
] as const;
function Brand() {
  return (
    <Link href="/" className="brand">
      <div className="brand-mark">
        <ShieldCheck size={26} />
      </div>
      <div>
        AURELIA<small>INSURANCE INTELLIGENCE</small>
      </div>
    </Link>
  );
}
export default function Application() {
  const path = usePathname(),
    router = useRouter();
  const [user, setUser] = useState<User | null>(null),
    [checking, setChecking] = useState(true),
    [menu, setMenu] = useState(false),
    [authError, setAuthError] = useState("");
  useEffect(() => {
    if (path === "/login") {
      setChecking(false);
      return;
    }
    let live = true;
    api
      .me()
      .then((u) => {
        if (live) {
          setUser(u);
          setAuthError("");
        }
      })
      .catch((e) => {
        if (e.status === 401) router.replace("/login");
        else if (live) setAuthError(e.message);
      })
      .finally(() => {
        if (live) setChecking(false);
      });
    return () => {
      live = false;
    };
  }, [path, router]);
  useEffect(() => {
    const expired = () => {
      setUser(null);
      router.replace("/login");
    };
    window.addEventListener("session-expired", expired);
    return () => window.removeEventListener("session-expired", expired);
  }, [router]);
  useEffect(() => {
    if (!menu) return;
    const sidebar = document.querySelector<HTMLElement>(".sidebar");
    const links = sidebar?.querySelectorAll<HTMLElement>("a,button");
    links?.[0]?.focus();
    const keydown = (event: KeyboardEvent) => {
      if (event.key === "Escape") setMenu(false);
      if (event.key === "Tab" && links?.length) {
        const first = links[0],
          last = links[links.length - 1];
        if (event.shiftKey && document.activeElement === first) {
          event.preventDefault();
          last.focus();
        } else if (!event.shiftKey && document.activeElement === last) {
          event.preventDefault();
          first.focus();
        }
      }
    };
    document.addEventListener("keydown", keydown);
    return () => {
      document.removeEventListener("keydown", keydown);
      document.querySelector<HTMLElement>(".mobile-menu")?.focus();
    };
  }, [menu]);
  if (path === "/login")
    return (
      <MotionConfig reducedMotion="user">
        <Login />
      </MotionConfig>
    );
  if (checking) return <Loading />;
  if (authError)
    return (
      <main className="connection-error">
        <Brand />
        <ErrorState message={authError} />
        <Button onClick={() => window.location.reload()}>Reconnect</Button>
        <Link href="/login">Return to sign in</Link>
      </main>
    );
  if (!user) return <Loading />;
  let screen: React.ReactNode;
  if (path === "/") screen = <Dashboard />;
  else if (path === "/claims/new") screen = <ClaimForm />;
  else if (path.startsWith("/claims/"))
    screen = <ClaimDetail id={path.split("/")[2]} />;
  else if (path.startsWith("/predictions/"))
    screen = <ResultScreen id={path.split("/")[2]} />;
  else if (path === "/predictions") screen = <Predictions />;
  else if (path === "/investigations") screen = <Investigations />;
  else if (path === "/comparison") screen = <Models comparison />;
  else if (path === "/models") screen = <Models />;
  else if (path === "/settings") screen = <Profile />;
  else
    screen = (
      <div className="empty">
        <h1>Page not found</h1>
        <Link href="/">Return to overview</Link>
      </div>
    );
  return (
    <UserContext.Provider value={user}>
      <MotionConfig reducedMotion="user">
        <div className="app-shell">
          <a className="skip" href="#main">
            Skip to content
          </a>
          {menu && (
            <button
              className="nav-scrim"
              onClick={() => setMenu(false)}
              aria-label="Close navigation"
            />
          )}
          <aside className={"sidebar " + (menu ? "open" : "")}>
            <Brand />
            <div className="nav-label">YOUR WORKSPACE</div>
            <nav>
              {nav
                .filter(
                  ([href]) =>
                    href !== "/investigations" || user.role !== "customer",
                )
                .map(([href, title, Icon]) => (
                  <Link
                    key={href}
                    href={href}
                    onClick={() => setMenu(false)}
                    className={path === href ? "active" : ""}
                    aria-current={path === href ? "page" : undefined}
                  >
                    <Icon size={19} />
                    {title}
                    {path === href && <span className="nav-dot" />}
                  </Link>
                ))}
            </nav>
            <div className="sidebar-note">
              <ShieldCheck size={24} />
              <h3>Intelligence with integrity.</h3>
              <p>Every assessment supports a human decision.</p>
              <span>RESEARCH · VERSION 2.0</span>
            </div>
            <div className="sidebar-user">
              <span className="avatar">{user.email[0].toUpperCase()}</span>
              <div>
                <strong>{user.email.split("@")[0]}</strong>
                <small>{user.role}</small>
              </div>
            </div>
          </aside>
          <div className="workspace">
            <header className="topbar">
              <button
                className="icon-button mobile-menu"
                aria-expanded={menu}
                aria-label="Toggle navigation"
                onClick={() => setMenu(!menu)}
              >
                <Menu />
              </button>
              <span>
                Workspace <span className="slash">/</span>{" "}
                {nav.find(([href]) => href === path)?.[1] ||
                  "Assessment details"}
              </span>
              <div className="topbar-right">
                <span className="date">
                  {new Date().toLocaleDateString(undefined, {
                    month: "long",
                    day: "numeric",
                    year: "numeric",
                  })}
                </span>
                <span className="divider" />
                <Link
                  href="/settings"
                  className="avatar"
                  aria-label="Open profile"
                >
                  {user.email[0].toUpperCase()}
                </Link>
              </div>
            </header>
            <motion.main
              id="main"
              key={path}
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.3 }}
            >
              {screen}
            </motion.main>
            <footer>
              © {new Date().getFullYear()} Aurelia · Insurance intelligence
              <span>Built for informed decisions.</span>
            </footer>
          </div>
        </div>
      </MotionConfig>
    </UserContext.Provider>
  );
}
function Login() {
  const router = useRouter();
  const [hydrated, setHydrated] = useState(false);
  useEffect(() => setHydrated(true), []);
  const [register, setRegister] = useState(false),
    [show, setShow] = useState(false),
    [error, setError] = useState("");
  const {
    register: field,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<{ email: string; password: string }>({
    resolver: zodResolver(credentials),
  });
  async function submit(values: { email: string; password: string }) {
    setError("");
    try {
      if (register) await api.register(values.email, values.password);
      await api.login(values.email, values.password);
      router.push("/");
    } catch (e) {
      setError((e as Error).message);
    }
  }
  return (
    <div className="auth-layout">
      <section className="auth-story">
        <Brand />
        <div className="auth-heading">
          <div className="eyebrow">CONFIDENCE, IN EVERY CLAIM</div>
          <h1>
            See beyond
            <br />
            the surface.
          </h1>
          <p>
            Automotive intelligence. Thoughtful protection.
            <br />A clearer path to every decision.
          </p>
        </div>
        <Scene scanning />
        <div className="auth-foot">
          <ShieldCheck size={18} /> Human judgment, intelligently supported.
        </div>
      </section>
      <section className="auth-form">
        <div className="eyebrow">YOUR INTELLIGENCE WORKSPACE</div>
        <h2>{register ? "Create your account." : "Welcome back."}</h2>
        <p>
          {register
            ? "Start your claim assessment journey."
            : "Sign in to a clearer view of risk."}
        </p>
        <form method="post" onSubmit={handleSubmit(submit)} noValidate>
          <label htmlFor="email">Email address</label>
          <input
            id="email"
            type="email"
            autoComplete="email"
            placeholder="you@company.com"
            {...field("email")}
            aria-invalid={!!errors.email}
          />
          {errors.email && (
            <span className="field-error">{errors.email.message}</span>
          )}
          <label htmlFor="password">Password</label>
          <div className="password">
            <input
              id="password"
              type={show ? "text" : "password"}
              autoComplete={register ? "new-password" : "current-password"}
              {...field("password")}
              aria-invalid={!!errors.password}
            />
            <button
              type="button"
              aria-label={show ? "Hide password" : "Show password"}
              onClick={() => setShow(!show)}
            >
              {show ? <EyeOff size={18} /> : <Eye size={18} />}
            </button>
          </div>
          {errors.password && (
            <span className="field-error">{errors.password.message}</span>
          )}
          {error && <ErrorState message={error} />}
          <Button type="submit" disabled={isSubmitting || !hydrated}>
            {isSubmitting
              ? "Connecting…"
              : register
                ? "Create account"
                : "Sign in securely"}
            <ArrowRight size={18} />
          </Button>
        </form>
        <p className="auth-switch">
          {register ? "Already have an account?" : "New to Aurelia?"}{" "}
          <button
            onClick={() => {
              setRegister(!register);
              setError("");
            }}
          >
            {register ? "Sign in" : "Create an account"}
          </button>
        </p>
        <div className="security-note">
          <ShieldCheck size={16} /> Your session is protected with secure
          server-managed cookies.
        </div>
      </section>
    </div>
  );
}
export function Logout() {
  const router = useRouter();
  const [error, setError] = useState(""),
    [busy, setBusy] = useState(false);
  return (
    <>
      {error && <ErrorState message={error} />}
      <Button
        secondary
        disabled={busy}
        onClick={async () => {
          setBusy(true);
          try {
            await api.logout();
            router.replace("/login");
          } catch (e) {
            setError((e as Error).message);
          } finally {
            setBusy(false);
          }
        }}
      >
        <LogOut size={16} /> Sign out
      </Button>
    </>
  );
}
