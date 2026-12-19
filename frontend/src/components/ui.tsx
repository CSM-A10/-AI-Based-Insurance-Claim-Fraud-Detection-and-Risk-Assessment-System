"use client";
import { useEffect, useState } from "react";
import { animate, useReducedMotion } from "framer-motion";
import Link from "next/link";
import {
  ArrowUpRight,
  AlertCircle,
  LoaderCircle,
  Inbox,
  ChevronLeft,
  ChevronRight,
} from "lucide-react";
export function Button({
  children,
  secondary = false,
  ...props
}: React.ButtonHTMLAttributes<HTMLButtonElement> & { secondary?: boolean }) {
  return (
    <button
      {...props}
      className={
        "button " + (secondary ? "secondary " : "") + (props.className || "")
      }
    >
      {children}
    </button>
  );
}
export function Title({
  eyebrow,
  title,
  description,
  action,
}: {
  eyebrow: string;
  title: string;
  description?: string;
  action?: React.ReactNode;
}) {
  return (
    <header className="page-title">
      <div>
        <div className="eyebrow">{eyebrow}</div>
        <h1>{title}</h1>
        {description && <p>{description}</p>}
      </div>
      {action}
    </header>
  );
}
export function ErrorState({ message }: { message: string }) {
  return (
    <div className="error-state" role="alert">
      <AlertCircle size={18} />
      {message}
    </div>
  );
}
export function Empty({
  title = "Nothing here yet",
  text = "Your records will appear here when available.",
}: {
  title?: string;
  text?: string;
}) {
  return (
    <div className="empty">
      <Inbox size={30} />
      <h3>{title}</h3>
      <p>{text}</p>
    </div>
  );
}
export function Loading() {
  return (
    <div className="loading" role="status">
      <LoaderCircle className="spin" /> Loading your workspace…
    </div>
  );
}
export function Badge({ children }: { children: React.ReactNode }) {
  return (
    <span
      className={"badge " + String(children).toLowerCase().replaceAll(" ", "-")}
    >
      {children}
    </span>
  );
}
export function Panel({
  children,
  title,
  subtitle,
}: {
  children: React.ReactNode;
  title?: string;
  subtitle?: string;
}) {
  return (
    <section className="panel">
      {title && (
        <div className="panel-heading">
          <div>
            <h2>{title}</h2>
            {subtitle && <p>{subtitle}</p>}
          </div>
        </div>
      )}
      {children}
    </section>
  );
}
export function ArrowLink({
  href,
  children,
}: {
  href: string;
  children: React.ReactNode;
}) {
  return (
    <Link className="text-link" href={href}>
      {children}
      <ArrowUpRight size={16} />
    </Link>
  );
}
export function Pager({
  offset,
  count,
  onChange,
}: {
  offset: number;
  count: number;
  onChange: (n: number) => void;
}) {
  return (
    <div className="pager">
      <span>
        Page {offset / 12 + 1} · {count} records
      </span>
      <Button
        secondary
        disabled={!offset}
        onClick={() => onChange(offset - 12)}
      >
        <ChevronLeft size={16} /> Previous
      </Button>
      <Button
        secondary
        disabled={count < 12}
        onClick={() => onChange(offset + 12)}
      >
        Next <ChevronRight size={16} />
      </Button>
    </div>
  );
}
export function useLoad<T>(fn: () => Promise<T>, key: string) {
  const [data, setData] = useState<T>(),
    [error, setError] = useState(""),
    [loading, setLoading] = useState(true);
  useEffect(() => {
    let live = true;
    setData(undefined);
    setLoading(true);
    setError("");
    fn()
      .then((d) => {
        if (live) setData(d);
      })
      .catch((e) => {
        if (live) setError(e.message);
      })
      .finally(() => {
        if (live) setLoading(false);
      });
    return () => {
      live = false;
    };
    // The caller supplies an explicit request key; inline loader identity must not refetch.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);
  return { data, error, loading };
}
export function DataState({
  loading,
  error,
}: {
  loading: boolean;
  error: string;
}) {
  return loading ? <Loading /> : error ? <ErrorState message={error} /> : null;
}
export const short = (id: string) => id.slice(0, 8).toUpperCase();
export const date = (value: string) =>
  new Date(value).toLocaleString(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  });

export function NumberTick({
  value,
  decimals = 0,
}: {
  value: number;
  decimals?: number;
}) {
  const [display, setDisplay] = useState(value);
  const reduced = useReducedMotion();
  useEffect(() => {
    if (reduced) {
      setDisplay(value);
      return;
    }
    const control = animate(0, value, { duration: 0.8, onUpdate: setDisplay });
    return () => control.stop();
  }, [value, reduced]);
  return (
    <span aria-label={value.toFixed(decimals)}>
      <span aria-hidden="true">{display.toFixed(decimals)}</span>
    </span>
  );
}
