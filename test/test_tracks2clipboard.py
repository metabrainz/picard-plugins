import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from picard.cluster import Cluster
from picard.metadata import Metadata
from plugins.tracks2clipboard import tracks2clipboard


class TestTracksToClipboard(unittest.TestCase):
    def copy_tracks(self, rows):
        cluster = Mock(spec=Cluster)
        cluster.files = []
        for tags in rows:
            metadata = Metadata(tags)
            metadata.length = 60000
            cluster.files.append(SimpleNamespace(metadata=metadata))

        with patch.object(tracks2clipboard.QtWidgets.QApplication, "clipboard") as clipboard:
            tracks2clipboard.CopyClusterToClipboard().callback([cluster])
        return clipboard.return_value.setText.call_args.args[0]

    def test_multiple_discs_with_repeated_track_numbers(self):
        text = self.copy_tracks([
            dict(discnumber="10", tracknumber="1", artist="Band", title="Encore"),
            dict(discnumber="2", tracknumber="2", artist="Guest", title="Duet"),
            dict(discnumber="2", tracknumber="1", artist="Band", title="Opening"),
            dict(discnumber="10", tracknumber="2", artist="Band", title="Finale"),
        ])
        self.assertEqual(text, "1. Opening - Band (1:00)\n2. Duet - Guest (1:00)\n"
                               "1. Encore - Band (1:00)\n2. Finale - Band (1:00)")

    def test_single_disc_without_disc_tags(self):
        text = self.copy_tracks([
            dict(tracknumber="2", artist="Band", title="Second"),
            dict(tracknumber="1", artist="Band", title="First"),
        ])
        self.assertEqual(text, "1. First (1:00)\n2. Second (1:00)")

    def test_number_tags_with_totals(self):
        text = self.copy_tracks([
            dict(discnumber="2/2", tracknumber="1/2", artist="Band", title="Encore"),
            dict(discnumber="1/2", tracknumber="2/2", artist="Band", title="Second"),
            dict(discnumber="1/2", tracknumber="1/2", artist="Band", title="First"),
        ])
        self.assertEqual(text, "1. First (1:00)\n2. Second (1:00)\n1. Encore (1:00)")

    def test_invalid_track_number_uses_cluster_position(self):
        text = self.copy_tracks([
            dict(tracknumber="", artist="Band", title="First"),
            dict(tracknumber="x", artist="Band", title="Second"),
        ])
        self.assertEqual(text, "1. First (1:00)\n2. Second (1:00)")
