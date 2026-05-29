import { AnimatePresence, motion } from "framer-motion";
import { useEffect, useState } from "react";
import { BrowserRouter, Route, Routes, useLocation } from "react-router-dom";
import { AppSplash } from "./components/AppSplash";
import { Layout } from "./components/Layout";
import { waitForAppBoot } from "./lib/appBoot";
import { Analyze } from "./pages/Analyze";
import { Home } from "./pages/Home";
import { Import } from "./pages/Import";
import { Progress } from "./pages/Progress";
import { Results } from "./pages/Results";

function AnimatedRoutes() {
  const location = useLocation();
  const hideNav = location.pathname.startsWith("/progress") || location.pathname.startsWith("/results");

  return (
    <Layout hideNav={hideNav}>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/import" element={<Import />} />
        <Route path="/analyze" element={<Analyze />} />
        <Route path="/progress/:jobId" element={<Progress />} />
        <Route path="/results/:jobId" element={<Results />} />
      </Routes>
    </Layout>
  );
}

export default function App() {
  const [ready, setReady] = useState(false);

  useEffect(() => {
    let cancelled = false;
    waitForAppBoot().then(() => {
      if (!cancelled) setReady(true);
    });
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <BrowserRouter>
      <AnimatePresence mode="wait">
        {!ready ? (
          <AppSplash key="splash" />
        ) : (
          <motion.div
            key="app"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.3, ease: [0.22, 1, 0.36, 1] }}
          >
            <AnimatedRoutes />
          </motion.div>
        )}
      </AnimatePresence>
    </BrowserRouter>
  );
}
