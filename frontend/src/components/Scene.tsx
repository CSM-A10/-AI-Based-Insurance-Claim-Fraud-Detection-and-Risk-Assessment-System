"use client";
import dynamic from "next/dynamic";
import { Component, useEffect, useRef, useState } from "react";
import { useReducedMotion } from "framer-motion";
import { ShieldCheck, Rotate3D } from "lucide-react";
const Vehicle = dynamic(() => import("./Vehicle"), {
  ssr: false,
  loading: () => <Fallback />,
});
export function Fallback() {
  return (
    <div className="scene-fallback">
      <ShieldCheck size={64} />
      <svg viewBox="0 0 420 150" role="img" aria-label="Automobile outline">
        <path
          d="M35 100L55 70L120 60L170 25H270L320 65L380 80L390 115H35Z"
          fill="#e9d9af"
          stroke="#a78641"
          strokeWidth="3"
        />
        <path d="M140 62L180 35H260L295 65Z" fill="#f9f7f0" />
        <circle cx="110" cy="115" r="26" fill="#444440" />
        <circle cx="320" cy="115" r="26" fill="#444440" />
      </svg>
      <span>Automotive protection, thoughtfully assessed.</span>
    </div>
  );
}
class Boundary extends Component<
  { children: React.ReactNode },
  { failed: boolean }
> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    return this.state.failed ? <Fallback /> : this.props.children;
  }
}
export default function Scene({ scanning = false }: { scanning?: boolean }) {
  const [supported, setSupported] = useState(false),
    [active, setActive] = useState(true),
    [info, setInfo] = useState(false),
    [paused, setPaused] = useState(false),
    [staticView, setStaticView] = useState(false);
  const [visible, setVisible] = useState(true);
  const reduced = useReducedMotion();
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const c = document.createElement("canvas");
    const gl = c.getContext("webgl2");
    setSupported(!!gl);
    gl?.getExtension("WEBGL_lose_context")?.loseContext();
    const observer = new IntersectionObserver(([entry]) =>
      setActive(entry.isIntersecting),
    );
    if (ref.current) observer.observe(ref.current);
    const visibility = () => setVisible(!document.hidden);
    document.addEventListener("visibilitychange", visibility);
    return () => {
      observer.disconnect();
      document.removeEventListener("visibilitychange", visibility);
    };
  }, []);
  return (
    <div ref={ref} className="scene">
      <Boundary>
        {supported && !staticView ? (
          <Vehicle
            active={active && visible && !paused}
            reduced={!!reduced}
            scanning={scanning}
            onInfo={() => setInfo((v) => !v)}
          />
        ) : (
          <Fallback />
        )}
      </Boundary>
      <div className="scene-tools">
        <button
          className="hotspot"
          aria-label="Vehicle assessment information"
          aria-expanded={info}
          onClick={() => setInfo(!info)}
        >
          +
        </button>
        {supported && (
          <>
            <button
              className="scene-toggle"
              disabled={staticView || !!reduced}
              onClick={() => setPaused(!paused)}
            >
              {paused ? "Resume motion" : "Pause motion"}
            </button>
            <button
              className="scene-toggle"
              onClick={() => setStaticView(!staticView)}
            >
              {staticView ? "3D view" : "Static view"}
            </button>
          </>
        )}
      </div>
      {info && (
        <div className="hotspot-note scene-info">
          Vehicle visual only. Assessment uses your submitted claim information.
        </div>
      )}
      <div className="scene-label">
        <Rotate3D size={14} />{" "}
        {supported && !staticView
          ? "Drag to explore · Scroll to zoom"
          : "Automotive protection · illustration"}
      </div>
    </div>
  );
}
