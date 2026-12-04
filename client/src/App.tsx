import { lazy, Suspense, useEffect, useState } from "react";
import { BrowserRouter as Router, Route, Routes } from "react-router-dom";
import { Capabilities, fetchCapabilities } from "./api/system";
import WelcomeCard from "./components/WelcomeCard/WelcomeCard";
import CapabilityGate from "./features/CapabilityGate";
import { optionalFeatures } from "./features/optionalFeatures";
import styles from "./App.module.css";

const MineMenu = lazy(() => import("./components/MineMenu/MineMenu"));

function App() {
  const [capabilities, setCapabilities] = useState<Capabilities | null>(null);

  useEffect(() => {
    void fetchCapabilities().then(setCapabilities);
  }, []);

  return (
    <div className="app-container">
      <Router>
        <Suspense fallback={<div>Loading...</div>}>
          <div className="content">
            <div className="container">
              <Routes>
                <Route
                  path="/"
                  element={<WelcomeCard capabilities={capabilities} />}
                />
                <Route path="/mine" element={<MineMenu />} />
                {optionalFeatures.map(
                  ({ path, label, capability, setup, Page }) => (
                    <Route
                      key={path}
                      path={path}
                      element={
                        <CapabilityGate
                          capabilities={capabilities}
                          required={capability}
                          pending={<div>Loading...</div>}
                          unavailable={
                            <div className={styles.unavailable}>
                              <p>
                                {label} is not enabled because it has not been
                                configured on the server.
                              </p>
                              <a href={setup.href}>{setup.label}</a>
                            </div>
                          }
                        >
                          <Page />
                        </CapabilityGate>
                      }
                    />
                  ),
                )}
                <Route path="*" element={<div>Page not found</div>} />
              </Routes>
            </div>
          </div>
        </Suspense>
      </Router>
    </div>
  );
}

export default App;
