"""The hosted viewer must only include the latest approved artwork and renders."""
import base64
import contextlib
import hashlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import fit
import gallery


class GalleryTests(unittest.TestCase):
    def setUp(self):
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        self.root = Path(stack.enter_context(TemporaryDirectory()))
        stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        self.settings = self.root / "sites.json"
        stack.enter_context(patch.object(gallery, "PREFERENCES", self.settings))
        self.site = self.root / "site"
        (self.site / ".openai").mkdir(parents=True)
        self.manifest = self.site / ".openai/hosting.json"
        fit.save(self.manifest, {"project_id": "example", "static": {"directory": "dist"}})
        self.catalog = self.site / "dist/catalog.json"
        self.project = self.root / "project"
        self.project.mkdir()
        fit.save(self.settings, {str(self.project): dict(project_id="example", after_verified_turn=True)})

    def release(self, key, version="one", decision="pass", draft=False):
        # The exporter copies image bytes from an already rendered review.
        folder = self.root / key / version
        (folder / "inspection").mkdir(parents=True)
        mesh = self.project / (key + ".res")
        mesh.write_text(version)
        fit.save(folder / "rig.json", {})
        media = {}
        def record(label):
            content = label.encode()
            sha = hashlib.sha256(content).hexdigest()
            media[sha] = "data:image/webp;base64," + base64.b64encode(content).decode()
            return sha
        current = record(key+version)
        asset = "res://" + mesh.name
        capture = dict(draft={"sculpt":"test"} if draft else {}, asset=asset, asset_sha=fit.sha(mesh),
                       material="", resources={asset:fit.sha(mesh)}, rig_sha=fit.sha(folder/"rig.json"),
                       vertices=42, triangles=24, files={"Front-paint.png":current},
                       spin={"frames":[current]*180,"step":2})
        data = dict(title=key, capture=capture, media=media,
                    views=[dict(id="Front", label="Front", source=record("reference"), paint=current,
                                previous=record("private-baseline"), clay=record("private-clay"))])
        doc = "const data = "+json.dumps(data)+";"
        for name in ["inspection.html","review.html"]:
            (folder/name).write_text(doc, encoding="utf-8")
        sha = fit.sha(folder/"review.html")
        fit.save(folder/"capture.json", capture)
        fit.save(folder/"inspection/plan.json",dict(comparison_sha256=sha, blockers=[], checks={"assembly":{}}))
        fit.save(folder/"inspection/notes.json",dict(comparison_sha256=sha,checks={"assembly":{
            "decision":decision, "observed":"Test fixture with a single front camera."}}))
        return folder

    def test_art_prompts_follow_only_the_approved_sheet_offline_and_online(self):
        directory = self.release("one")
        data = gallery.verified(directory, self.project)
        source = data["views"][0]["source"]
        steps = [{"title":"Original", "text":"A red gem </script>"},
                 {"title":"Edit", "text":"Change the background"}]
        fit.save(self.project/"viewer-prompts.json", {source:steps, "other":"Never published"})
        gallery.finish(directory, self.project, data, local_only=True)
        page = (directory/"viewer.html").read_text(encoding="utf-8")
        self.assertIn("Change the background", page)
        self.assertNotIn("A red gem </script>", page)
        self.assertNotIn("Never published", page)
        item, = gallery.publish_files(self.site, [directory], self.project)
        self.assertEqual(item["prompts"], {"0":steps})
        # Replacing a sheet must also retire its old prompt.
        fit.save(self.project/"viewer-prompts.json", {"other":steps})
        item, = gallery.publish_files(self.site, [directory], self.project)
        self.assertNotIn("prompts", item)

    def test_gallery_replaces_one_entry_and_excludes_private_media(self):
        a, b = self.release("one"), self.release("two")
        gallery.publish_files(self.site, [a,b], self.project)
        c = self.release("one","new")
        gallery.publish_files(self.site, [c], self.project)
        models = fit.read(self.catalog)["models"]
        self.assertEqual([m["id"] for m in models],["one","two"])
        self.assertEqual(len(models[0]["spin"]),180)
        for item, expected in zip(models, (b"onenew", b"twoone")):
            self.assertEqual(len({v["pack"] for v in item["spin"][1:]}), 12)
            for frame in item["spin"][1:]:
                path, digest = frame["pack"].split("?v=")
                package = (self.site / "dist" / path).read_bytes()
                self.assertEqual(hashlib.sha256(package).hexdigest()[:16], digest)
                start = frame["offset"]
                self.assertEqual(package[start:start + frame["length"]], expected)
        root = self.site / "dist/models"
        self.assertEqual({p.read_bytes() for p in root.rglob("*.webp")},{b"reference",b"onenew",b"twoone"})
        self.assertNotIn(str(self.project),self.catalog.read_text())

    def test_preview_failure_stale_model_and_changed_page_are_rejected(self):
        good = self.release("keep")
        gallery.publish_files(self.site, [good], self.project)
        before = self.catalog.read_bytes()
        stale, changed = self.release("stale"), self.release("changed")
        (self.project/"stale.res").write_text("different mesh")
        (changed/"review.html").write_text("replacement")
        for item in (self.release("preview",draft=True), self.release("open",decision="fix"), stale, changed):
            with self.assertRaises(ValueError):
                gallery.publish_files(self.site,[good,item],self.project)
            self.assertEqual(before, self.catalog.read_bytes())

    def test_opt_in_destination_and_receipt(self):
        folder = self.release("model")
        data = gallery.verified(folder,self.project)
        queue = gallery.queue_path(self.project)
        gallery.finish(folder,self.project,data,local_only=True)
        self.assertFalse(queue.exists())
        self.assertNotIn("private-baseline", (folder/"viewer.html").read_text(encoding="utf-8"))
        self.assertIsNone(gallery.binding(self.root))
        gallery.finish(folder,self.project,data)
        self.assertTrue(fit.read(queue))
        with self.assertRaises(ValueError):
            gallery.scheduled(self.root,self.site,False)
        manifest = fit.read(self.manifest)
        fit.save(self.manifest,dict(manifest,project_id="other"))
        with self.assertRaises(ValueError):
            gallery.scheduled(self.project,self.site,False)
        self.assertFalse(self.catalog.exists())
        fit.save(self.manifest,manifest)
        gallery.scheduled(self.project,self.site,False)
        self.assertTrue(fit.read(queue))
        gallery.scheduled(self.project,self.site,True)
        self.assertFalse(fit.read(queue))

    def test_newer_release_survives_completion_of_an_older_one(self):
        a = self.release("newer")
        gallery.finish(a,self.project,gallery.verified(a,self.project))
        gallery.scheduled(self.project,self.site,False)
        b = self.release("newer","two")
        gallery.finish(b,self.project,gallery.verified(b,self.project))
        with self.assertRaises(ValueError):
            gallery.scheduled(self.project,self.site,True)
        self.assertEqual(len(fit.read(gallery.queue_path(self.project))),1)


if __name__ == "__main__":
    unittest.main()
