import { lazy, Suspense, useEffect, useState } from "react";
import { BrowserRouter as Router, Route, Routes } from "react-router-dom";
import { Capabilities, fetchCapabilities } from "./api/capabilities";
import WelcomeCard from "./components/WelcomeCard/WelcomeCard";

const MineMenu = lazy(() => import("./components/MineMenu/MineMenu"));
const Chat = lazy(() => import("./components/Chat/Chat"));
const TTS = lazy(() => import("./components/TTS/TTS"));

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
                  element={
                    <WelcomeCard
                      chat={capabilities?.chat === true}
                      tts={capabilities?.tts === true}
                    />
                  }
                />
                <Route path="/mine" element={<MineMenu />} />
                {capabilities === null ? (
                  <>
                    <Route path="/chat" element={<div>Loading...</div>} />
                    <Route path="/tts" element={<div>Loading...</div>} />
                  </>
                ) : (
                  <>
                    {capabilities.chat && (
                      <Route path="/chat" element={<Chat />} />
                    )}
                    {capabilities.tts && (
                      <Route path="/tts" element={<TTS />} />
                    )}
                  </>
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
