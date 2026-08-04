from importlib import import_module

from django.conf import settings


class PlaybackUnavailable(Exception):
    """The configured provider cannot issue a playback credential yet."""


class UnconfiguredPlaybackProvider:
    def issue(self, *, asset, user=None):
        raise PlaybackUnavailable("视频播放服务尚未配置。")


def _provider_instance():
    dotted_path = settings.LEARNING_PLAYBACK_PROVIDER
    module_path, class_name = dotted_path.rsplit(".", 1)
    provider_class = getattr(import_module(module_path), class_name)
    return provider_class()


def issue_playback(*, asset, user=None):
    playback = _provider_instance().issue(asset=asset, user=user)
    if not playback.get("stream_url") or not playback.get("expires_at"):
        raise PlaybackUnavailable("播放服务未返回有效凭证。")
    return playback
