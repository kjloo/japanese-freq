import { FunctionComponent } from "react";
import { useNavigate } from "react-router-dom";
import type { Capabilities } from "../../api/capabilities";

const WelcomeCard: FunctionComponent<Capabilities> = ({ chat, tts }) => {
  const navigate = useNavigate();

  const handleMineClick = () => {
    navigate("/mine");
  };

  const handleChatClick = () => {
    navigate("/chat");
  };

  const handleTTSClick = () => {
    navigate("/tts");
  };

  return (
    <div className="card">
      <h1 className="title">Welcome</h1>
      <p className="text">Get started by clicking the button below</p>

      <button className="start-button" onClick={handleMineClick}>
        Mine
      </button>

      {chat && (
        <button className="start-button" onClick={handleChatClick}>
          Chat
        </button>
      )}

      {tts && (
        <button className="start-button" onClick={handleTTSClick}>
          TTS
        </button>
      )}
    </div>
  );
};

export default WelcomeCard;
