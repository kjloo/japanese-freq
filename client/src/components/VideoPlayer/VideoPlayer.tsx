import { useRef, useState, useEffect, FunctionComponent } from "react";
import DOMPurify from "dompurify";
import { createAnkiDeckCard, fetchAnkiConfig } from "../../api/anki";
import { fetchVideoSubtitles, getVideoStreamUrl } from "../../api/video";
import styles from "./VideoPlayer.module.css";
import { ProcessVideoSettings } from "../../types/ProcessVideoSettings";
import { AnkiConfig } from "../../types/AnkiTypes";

interface VideoPlayerProps {
  source: string;
  settings: ProcessVideoSettings;
}

interface Subtitle {
  start: number;
  end: number;
  text: string;
}

const parseVTT = (data: string[]): Subtitle[] => {
  const subtitles: Subtitle[] = [];
  let start = 0;
  let end = 0;
  let text = "";

  data.forEach((line, index) => {
    if (!line.trim() || line.trim() === "WEBVTT") {
      return;
    }

    const timeMatch = line.match(
      /((\d{2}:)?\d{2}:\d{2}[,.]\d{3}) --> ((\d{2}:)?\d{2}:\d{2}[,.]\d{3})/,
    );
    if (timeMatch) {
      start = parseTime(timeMatch[1]);
      end = parseTime(timeMatch[3]);
      text = data[index + 1]?.trim() || "";
      if (text) {
        subtitles.push({ start, end, text });
      }
    }
  });

  return subtitles;
};

const parseTime = (time: string): number => {
  const parts = time.split(":");
  let hours = "0";
  let minutes = "0";
  let seconds = "0.0";

  if (parts.length === 3) {
    [hours, minutes, seconds] = parts;
  } else if (parts.length === 2) {
    [minutes, seconds] = parts;
  }

  const [secs, millis] = seconds.split(".");
  return (
    parseInt(hours) * 3600 +
    parseInt(minutes) * 60 +
    parseInt(secs) +
    parseFloat(`0.${millis}`)
  );
};

const VideoPlayer: FunctionComponent<VideoPlayerProps> = ({
  source,
  settings,
}) => {
  const videoRef = useRef<HTMLVideoElement>(null); // Reference to the video element
  const [progress, setProgress] = useState(0); // State to track video progress
  const [isPlaying, setIsPlaying] = useState(false); // State to track if the video is playing
  const [videoUrl, setVideoUrl] = useState<string | null>(null); // State to store the video URL
  const [subtitles, setSubtitles] = useState<Subtitle[]>([]); // Parsed subtitles
  const [currentSubtitle, setCurrentSubtitle] = useState<string>(""); // Current subtitle text
  const [config, setConfig] = useState<AnkiConfig | null>(null); // State to store the Anki configuration

  useEffect(() => {
    setVideoUrl(getVideoStreamUrl(source));
  }, [source]);

  useEffect(() => {
    if (!settings.anki_config_id) return;
    const configId = settings.anki_config_id;
    const getConfig = async () => {
      try {
        setConfig(await fetchAnkiConfig(configId));
      } catch (error) {
        console.error("Error fetching Anki configuration:", error);
      }
    };
    void getConfig();
  }, [settings.anki_config_id]);

  useEffect(() => {
    // Fetch and parse subtitles along with ignored words
    fetchVideoSubtitles(source, settings)
      .then(({ subtitles: subtitleContent }) => {
        const parsedSubtitles = parseVTT(subtitleContent);
        setSubtitles(parsedSubtitles);
      })
      .catch((error) => {
        console.error("Error fetching subtitles:", error);
      });
  }, [source, settings]);

  const handlePlayPause = (pause: boolean | null) => {
    if (!videoRef.current) return;

    let shouldPlay: boolean;
    if (pause === null) {
      shouldPlay = !isPlaying;
    } else {
      shouldPlay = !pause;
    }

    if (shouldPlay) {
      videoRef.current.play();
    } else {
      videoRef.current.pause();
    }
    setIsPlaying(shouldPlay);
  };

  const handleProgress = () => {
    if (videoRef.current) {
      const currentTime = videoRef.current.currentTime;
      const duration = videoRef.current.duration;
      setProgress((currentTime / duration) * 100);

      // Update the current subtitle
      const current = subtitles.find(
        (subtitle) =>
          currentTime >= subtitle.start && currentTime <= subtitle.end,
      );
      setCurrentSubtitle(current ? current.text : "");
    }
  };

  const handleSeek = (event: React.ChangeEvent<HTMLInputElement>) => {
    if (videoRef.current) {
      const newTime =
        (Number(event.target.value) / 100) * videoRef.current.duration;
      videoRef.current.currentTime = newTime;
      setProgress(Number(event.target.value));
    }
  };

  const handleAnkiCardCreation = async () => {
    handlePlayPause(true);
    if (!config) return;
    try {
      await createAnkiDeckCard(config.deck_id, config);
    } catch (error) {
      console.error("Error creating Anki card:", error);
    }
  };

  const sanitizedSubtitle = (subtitle: string) => {
    return DOMPurify.sanitize(subtitle);
  };

  return (
    <div className={styles.videoPlayer}>
      <div className={styles.videoContainer}>
        {videoUrl ? (
          <video
            ref={videoRef}
            src={videoUrl}
            className={styles.videoElement}
            onTimeUpdate={handleProgress}
            controls
          />
        ) : (
          <p>Loading video...</p>
        )}
        <div
          className={styles.subtitleContainer}
          dangerouslySetInnerHTML={{
            __html: sanitizedSubtitle(currentSubtitle).replace(/\n/g, "<br />"),
          }}
        ></div>
      </div>
      <div className={styles.videoControls}>
        <button
          onClick={() => handlePlayPause(null)}
          className={styles.playPauseButton}
        >
          {isPlaying ? "Pause" : "Play"}
        </button>
        <input
          type="range"
          min="0"
          max="100"
          value={progress}
          onChange={handleSeek}
          className={styles.progressBar}
        />
        <span className={styles.progressText}>{Math.round(progress)}%</span>
        {settings.anki_config_id && (
          <button
            onClick={handleAnkiCardCreation}
            className={styles.playPauseButton}
          >
            Create Anki Card
          </button>
        )}
      </div>
    </div>
  );
};

export default VideoPlayer;
