import { lazy, Suspense } from "react";
import { BrowserRouter as Router, Route, Routes } from "react-router-dom";
import WelcomeCard from "./components/WelcomeCard/WelcomeCard";

const MineMenu = lazy(() => import("./components/MineMenu/MineMenu"));
const Chat = lazy(() => import("./components/Chat/Chat"));
const TTS = lazy(() => import("./components/TTS/TTS"));

function App() {
  return (
    <div className="app-container">
      <Router>
        <Suspense fallback={<div>Loading...</div>}>
          <div className="content">
            <div className="container">
              <Routes>
                <Route path="/" element={<WelcomeCard />} />
                <Route path="/mine" element={<MineMenu />} />
                <Route path="/chat" element={<Chat />} />
                <Route path="/tts" element={<TTS />} />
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
