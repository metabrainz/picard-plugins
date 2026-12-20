# -*- coding: utf-8 -*-

PLUGIN_NAME = "Copy Cluster to Clipboard"
PLUGIN_AUTHOR = "Michael Elsdörfer, Sambhav Kothari"
PLUGIN_DESCRIPTION = "Exports a cluster's tracks to the clipboard, so it can be copied into the tracklist field on MusicBrainz"
PLUGIN_VERSION = "1.1"
PLUGIN_API_VERSIONS = ["2.0"]


from PyQt5 import QtWidgets
from picard.cluster import Cluster
from picard.util import format_time
from picard.ui.itemviews import BaseAction, register_cluster_action


def parse_number(value, default):
    """Return the leading number of a tag such as "2" or "2/3"."""
    try:
        return int(str(value).split("/")[0])
    except (TypeError, ValueError):
        return default


class CopyClusterToClipboard(BaseAction):
    NAME = "Copy Cluster to Clipboard..."

    def callback(self, objs):
        if len(objs) != 1 or not isinstance(objs[0], Cluster):
            return
        cluster = objs[0]

        artists = set()
        for file in cluster.files:
            artists.add(file.metadata["artist"])

        tracks = []
        for position, file in enumerate(cluster.files, start=1):
            metadata = file.metadata
            disc_number = parse_number(metadata["discnumber"], 1)
            track_number = parse_number(metadata["tracknumber"], position)

            if len(artists) > 1:
                line = "%s. %s - %s (%s)" % (
                    track_number, metadata["title"], metadata["artist"], format_time(metadata.length))
            else:
                line = "%s. %s (%s)" % (track_number, metadata["title"], format_time(metadata.length))
            tracks.append((disc_number, track_number, line))

        clipboard = QtWidgets.QApplication.clipboard()
        clipboard.setText("\n".join(line for _, _, line in sorted(tracks)))


register_cluster_action(CopyClusterToClipboard())
