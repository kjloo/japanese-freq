import json
from queue import Queue
from threading import Lock

from app.module.dictionary_module import ignore_list, ignore_list_file
from app.module.logging_module import logger
from app.module.socket_module import socketio
from app.repository.word.word_repository import word_repository
from app.service.anki import anki_service

_pending_responses: dict[str, tuple[str, Queue[bool]]] = {}
_pending_lock = Lock()


def get_ignore_list() -> set[str]:
    return ignore_list


def update_from_anki(deck_id: int, field_name: str) -> list[str]:
    """
    Update the ignore list with words from Anki.
    :param deck_id: The ID of the Anki deck.
    :param field_name: The name of the field to extract from Anki.
    :return: A list of words from the Anki deck.
    """
    anki_words = anki_service.get_cards_in_deck(deck_id, field_name)
    logger.debug(f"Words from Anki: {anki_words}")

    _update_ignore_list(anki_words)
    return list(ignore_list)


def update_from_file() -> list[str]:
    """
    Update the ignore list from a file.
    :return: A list of words from the ignore list file.
    """
    word_repository.add_words(list(ignore_list))
    return word_repository.get_words()


def export_to_file() -> list[str]:
    """
    Export the ignore list to a file.
    """
    _write_to_file(list(ignore_list))
    logger.debug(f"Ignore list exported to {ignore_list_file}")
    return list(ignore_list)


@socketio.on("word_response")
def _handle_response(sid: str, response: dict) -> None:
    if not isinstance(response, dict) or not isinstance(response.get("answer"), bool):
        return

    with _pending_lock:
        pending = _pending_responses.get(sid)
        if pending is None or response.get("word") != pending[0]:
            return
        del _pending_responses[sid]
        pending[1].put_nowait(response["answer"])


def ask_user(content: dict, sid: str) -> dict:
    """
    Asks user if they already know the word and waits for their response.
    Removes words with a True response from the data dictionary and adds them to the ignore list file.
    """
    for word in list(content.keys()):
        logger.debug(f"Requesting user input for word: {word}")
        response: Queue[bool] = Queue(maxsize=1)
        with _pending_lock:
            if sid in _pending_responses:
                raise RuntimeError("Word Check is already waiting for this socket.")
            _pending_responses[sid] = (word, response)

        try:
            socketio.emit(
                "word_check",
                {
                    "word": word,
                    "frequency": content[word]["frequency"],
                    "definition": content[word]["definition"],
                },
                to=sid,
            )
            if response.get():
                content.pop(word, None)
                _update_ignore_list([word])
        finally:
            with _pending_lock:
                if _pending_responses.get(sid) == (word, response):
                    del _pending_responses[sid]

    return content


def _update_ignore_list(word_list: list[str]) -> None:
    """
    Update the ignore list by adding a word to it.
    :param word_list: The list of words to be added to the ignore list.
    """
    ignore_list.update(word_list)
    word_repository.add_words(word_list)


def _write_to_file(word_list: list[str]) -> None:
    """
    Write the ignore list to a file.
    :param word_list: The list of words to be added to the ignore list.
    """
    with open(ignore_list_file, "w", encoding="utf-8") as f:
        json.dump(word_list, f, ensure_ascii=False, indent=4)
