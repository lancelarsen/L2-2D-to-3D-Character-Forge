"""The hosted viewer must only include the latest approved artwork and renders."""
import base64
import contextlib
import hashlib
import io
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from PIL import Image

import fit
import gallery


def animated_triangle(edit=None, metadata=False, seconds=(0,.5,1), heights=(0,.1,0),
                      names=("Walk", "Run", "LimpLeft", "LimpRight")):
    """A self-contained skinned mesh with three samples for each gait."""
    views = []
    binary = bytearray()
    accessors = []
    def view(data):
        binary.extend(bytes(-len(binary) % 4))
        views.append(dict(buffer=0, byteOffset=len(binary), byteLength=len(data)))
        binary.extend(data)
        return len(views) - 1

    def attribute(kind, numbers, component=5126, **kwargs):
        data = struct.pack("<" + ("B" if component == 5121 else "f") * len(numbers), *numbers)
        accessors.append(dict(type=kind, count=3, componentType=component, bufferView=view(data), **kwargs))
        return len(accessors) - 1

    attributes = dict(POSITION=attribute("VEC3", [0,0,0, 1,0,0, 0,1,0], min=[0,0,0], max=[1,1,0]),
                      JOINTS_0=attribute("VEC4", [0]*12, 5121),
                      WEIGHTS_0=attribute("VEC4", [1,0,0,0]*3))
    times = attribute("SCALAR", seconds, min=[0], max=[1])
    poses = attribute("VEC3", [v for y in heights for v in (0,y,0)])
    clips = [dict(name=name, samplers=[dict(input=times, output=poses)],
                  channels=[dict(sampler=0, target=dict(node=1, path="translation"))])
             for name in names]
    texture = io.BytesIO()
    Image.new("RGB", (1,1)).save(texture, format="PNG")
    image = view(texture.getvalue() + (b"private" if metadata else b""))
    doc = dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=[0,1])],
               nodes=[dict(mesh=0, skin=0), dict(name="Foot_L")], skins=[dict(joints=[1])],
               meshes=[dict(primitives=[dict(attributes=attributes)])], accessors=accessors,
               animations=clips, buffers=[dict(byteLength=len(binary))], bufferViews=views,
               images=[dict(mimeType="image/png", bufferView=image)])
    if edit:
        edit(doc)
    payload = json.dumps(doc).encode()
    payload += b" " * (-len(payload) % 4)
    binary.extend(bytes(-len(binary) % 4))
    return (struct.pack("<4sIII4s", b"glTF", 2, 28 + len(payload) + len(binary), len(payload), b"JSON")
            + payload + struct.pack("<I4s", len(binary), b"BIN\0") + binary)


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

    def test_required_seam_review_cannot_be_omitted(self):
        directory = self.release("sewn")
        # Simulate accepted numerical evidence. The pass on the matching
        # visual seam replay is a separate requirement.
        plan = fit.read(directory/"inspection/plan.json")
        notes = fit.read(directory/"inspection/notes.json")
        plan["checks"]["garment/coat"] = {}
        notes["checks"]["garment/coat"] = dict(decision="pass", observed="The coat clears both elbows in the wind.")
        rig = directory/"rig.json"
        fit.save(rig, {"garments": {"coat": {"seams": {"joins": {"back": {}}}}}})
        data = json.loads((directory/"review.html").read_text().split(" = ", 1)[1][:-1])
        data["capture"]["rig_sha"] = fit.sha(rig)
        data["garment_evidence"] = "accepted"
        fit.save(directory/"capture.json", data["capture"])
        for page in ("inspection.html","review.html"):
            (directory/page).write_text("const data = "+json.dumps(data)+";")
        plan["comparison_sha256"] = notes["comparison_sha256"] = fit.sha(directory/"review.html")
        def verify():
            fit.save(directory/"inspection/plan.json", plan)
            fit.save(directory/"inspection/notes.json", notes)
            return gallery.verified(directory, self.project)
        with patch.object(gallery.garment_check, "inspect", return_value="accepted"):
            with self.assertRaisesRegex(ValueError, "Missing moving seam review"):
                verify()
            plan["checks"]["seams/coat"] = {"require_pass": True}
            notes["checks"]["seams/coat"] = dict(decision="pass", observed="Back joins stay closed on both sleeves during the loop.")
            self.assertEqual(verify()["garment_evidence"], "accepted")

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

    def test_model_update_keeps_site_player_for_retained_encounters(self):
        gallery.publish_files(self.site, [self.release("one")], self.project)
        catalog = fit.read(self.catalog)
        catalog["models"][0].update(encounter={"player": "models/one/player.js"}, motion={"src": "one.glb"})
        fit.save(self.catalog, catalog)
        runtime = {"index.html": b"<script data-l2-encounters></script>", "viewer.js": b"custom",
                   "viewer.css": b"controls", "motion.js": b"motion"}
        for name, content in runtime.items():
            (self.catalog.parent / name).write_bytes(content)
        gallery.publish_files(self.site, [self.release("two")], self.project)
        self.assertEqual([m["id"] for m in fit.read(self.catalog)["models"]], ["one", "two"])
        for name, content in runtime.items():
            self.assertEqual((self.catalog.parent / name).read_bytes(), content)
        gallery.publish_files(self.site, [self.release("one", "new")], self.project)
        self.assertFalse((self.catalog.parent / "motion.js").exists())
        self.assertEqual((self.catalog.parent / "viewer.js").read_bytes(),
                         (gallery.TEMPLATE / "viewer.js").read_bytes())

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

    def approve_motion(self, data, raw=None):
        file = self.project / "private" / "local-name.glb"
        file.parent.mkdir(exist_ok=True)
        file.write_bytes(animated_triangle() if raw is None else raw)
        source = data["views"][0]["source"]
        motion = dict(model="one", file="private/local-name.glb", sha256=fit.sha(file),
                      strides=dict(Walk=1, Run=2.3, LimpLeft=.7, LimpRight=.8))
        fit.save(self.project/"viewer-motion.json", {source:motion})
        return source, motion

    def approve_levels(self, data, suffixes=("1", "2", "", "4", "5")):
        limps = [side + suffix for side in ("LimpLeft", "LimpRight") for suffix in suffixes]
        source, entry = self.approve_motion(data, animated_triangle(names=["Walk", "Run", *limps]))
        entry["limpLevels"] = {"count":len(suffixes), "default":suffixes.index("")+1}
        entry["strides"].update({name: .9-i*.01 for i, name in enumerate(limps)})
        entry["contacts"] = {name: [0, .4+i*.01, 1] for i, name in enumerate(limps)}
        fit.save(self.project/"viewer-motion.json", {source:entry})
        return source, entry

    def test_limp_levels_offline_and_hosted(self):
        folder = self.release("one")
        data = gallery.verified(folder, self.project)
        source, entry = self.approve_levels(data)
        entry["contacts"]["Walk"] = [0, .23, .5, .74, 1]
        fit.save(self.project/"viewer-motion.json", {source:entry})
        gallery.finish(folder, self.project, data, local_only=True)
        page = (folder/"viewer.html").read_text(encoding="utf-8")
        local, _ = json.JSONDecoder().raw_decode(page.split("window.gallery=",1)[1])
        gallery.publish_files(self.site, [folder], self.project)
        for catalog in (local, fit.read(self.catalog)):
            motion = catalog["models"][0]["motion"]
            self.assertEqual(motion.keys(), {"src", "strides", "contacts", "limpLevels"})
            for key in ("strides", "contacts", "limpLevels"):
                self.assertEqual(motion[key], entry[key])

    def test_limp_levels_bounds_and_legacy_contacts(self):
        data = gallery.verified(self.release("one"), self.project)
        for suffixes in (("", "2"), ("1","2","3","4","5","6","7","8","")):
            source, entry = self.approve_levels(data, suffixes)
            result = gallery.motion(self.project, {source:0}, "one", lambda *args: "ok")
            self.assertEqual(result["limpLevels"], entry["limpLevels"])
            self.assertEqual(len(result["strides"]), 2 + 2 * len(suffixes))
        source, entry = self.approve_motion(data)
        entry["contacts"] = {"Walk":[0, .24, .5, .76, 1]}
        fit.save(self.project/"viewer-motion.json", {source:entry})
        result = gallery.motion(self.project, {source:0}, "one", lambda *args: "ok")
        self.assertNotIn("limpLevels", result)
        self.assertEqual(result["contacts"], entry["contacts"])

    def test_limp_levels_reject_bad_metadata_and_incomplete_timing(self):
        data = gallery.verified(self.release("one"), self.project)
        source, entry = self.approve_levels(data)
        levels = entry["limpLevels"]
        invalid = [None, {}, [], {"count":5}, {"default":3}, dict(levels, private="hidden")]
        invalid.extend(dict(levels, count=n) for n in (True, 1, 10, 5.0, "5"))
        invalid.extend(dict(levels, default=n) for n in (True, 0, 6, 3.0, "3"))
        for value in invalid:
            with self.subTest(levels=value), self.assertRaisesRegex(ValueError, "limpLevels"):
                gallery.gait_names(dict(entry, limpLevels=value))
        def omit(values, key):
            return {k:v for k,v in values.items() if k != key}
        contacts, strides = entry["contacts"], entry["strides"]
        for override in (dict(contacts={}), dict(contacts=omit(contacts, "LimpLeft")),
                         dict(contacts=omit(contacts, "LimpRight2")),
                         dict(contacts=dict(contacts, LimpLeft3=[0,.5,1])),
                         dict(contacts=dict(contacts, LimpLeft5=[0,.6,.5,.8,1])),
                         dict(strides=omit(strides, "LimpLeft4")),
                         dict(strides=dict(strides, LimpLeft5=0)),
                         dict(strides=dict(strides, LimpLeft3=.5))):
            fit.save(self.project/"viewer-motion.json", {source:dict(entry, **override)})
            with self.assertRaises(ValueError):
                gallery.motion(self.project, {source:0}, "one", lambda *args: self.fail("Unexpected write"))

    def test_limp_levels_require_exact_glb_names_and_approval(self):
        data = gallery.verified(self.release("one"), self.project)
        source, entry = self.approve_levels(data)
        file = self.project/entry["file"]
        with self.assertRaises(ValueError):
            gallery.check_motion(file.read_bytes())  # Extra clips require explicit levels.
        names = list(entry["strides"])
        for bad in (names[:-1], names + ["LimpLeft3"], names[:-1] + ["LimpLeft"],
                    names[:-1] + ["LimpRight3"], names[:-1] + ["Walk5"]):
            file.write_bytes(animated_triangle(names=bad))
            fit.save(self.project/"viewer-motion.json", {source:dict(entry, sha256=fit.sha(file))})
            with self.assertRaises(ValueError):
                gallery.motion(self.project, {source:0}, "one", lambda *args: self.fail("Unexpected write"))

    def test_wind_follows_only_identical_hosted_motion(self):
        folder = self.release("one")
        _, entry = self.approve_motion(gallery.verified(folder, self.project))
        item, = gallery.publish_files(self.site, [folder], self.project)
        path = self.catalog.parent / "models/one/wind.bin"
        path.write_bytes(b"WND1" + bytes.fromhex(entry["sha256"]) + b"cache")
        url = "models/one/wind.bin?v=" + fit.sha(path)[:16]
        item["motion"]["wind"] = url
        drape = path.with_name("drape.bin")
        drape.write_bytes(b"WND1" + bytes.fromhex(entry["sha256"]) + b"second garment")
        item["motion"]["drape"] = "models/one/drape.bin?v=" + fit.sha(drape)[:16]
        jump = path.with_name("jump.bin")
        jump.write_bytes(b"JMP1" + bytes.fromhex(entry["sha256"]) + b"poses")
        item["motion"]["jump"] = "models/one/jump.bin?v=" + fit.sha(jump)[:16]
        fit.save(self.catalog, {"schema":gallery.SCHEMA, "models":[item]})
        updated, = gallery.publish_files(self.site, [folder], self.project)
        self.assertEqual(updated["motion"]["wind"], url)
        self.assertEqual(updated["motion"]["jump"], item["motion"]["jump"])
        self.assertEqual(updated["motion"]["drape"], item["motion"]["drape"])
        self.assertTrue(drape.is_file())
        self.assertTrue(jump.is_file())
        self.assertTrue(path.is_file())
        path.write_bytes(b"unexpected replacement")
        with self.assertRaisesRegex(ValueError, "wind track changed"):
            gallery.publish_files(self.site, [folder], self.project)
        (self.project / "viewer-motion.json").unlink()
        gallery.publish_files(self.site, [folder], self.project)
        self.assertFalse(path.exists())
        self.assertFalse(jump.exists())
        self.assertFalse(drape.exists())

    def test_joint_wind_tracks_follow_verified_rig_and_can_be_removed(self):
        folder = self.release("one")
        data = gallery.verified(folder, self.project)
        source, entry = self.approve_motion(data)
        meta = json.dumps(dict(bones=[0], maxWind=1, scale=.00001, clips=dict.fromkeys(entry["strides"], 2))).encode()
        meta += b" " * (-len(meta) % 4)
        track = self.project / "cloth.bin"
        raw = b"WNB1" + bytes.fromhex(entry["sha256"]) + struct.pack("<I", len(meta)) + meta + bytes(96)
        track.write_bytes(raw)
        spec = dict(file=track.name, sha256=fit.sha(track))
        settings = self.project / "viewer-motion.json"
        fit.save(settings, {source:dict(entry, tracks={"wind":spec})})
        gallery.finish(folder, self.project, data)
        self.assertIn(base64.b64encode(raw).decode(), (folder/"viewer.html").read_text(encoding="utf-8"))
        gallery.scheduled(self.project, self.site, False)
        out = self.catalog.parent / "models/one/wind.bin"
        self.assertEqual(out.read_bytes(), raw)
        for bad in [dict(spec, file="../cloth.bin"), dict(spec, sha256="0"*64)]:
            fit.save(settings, {source:dict(entry, tracks={"wind":bad})})
            with self.assertRaises(ValueError):
                gallery.motion(self.project, {source:0}, "one", lambda *args: "")
        for invalid in (raw[:-2], raw[:4]+bytes(32)+raw[36:]):
            track.write_bytes(invalid)
            fit.save(settings, {source:dict(entry, tracks={"wind":dict(spec, sha256=fit.sha(track))})})
            with self.assertRaises(ValueError):
                gallery.motion(self.project, {source:0}, "one", lambda *args: "")
        fit.save(settings, {source:dict(entry, tracks={})})
        gallery.finish(folder, self.project, data)
        gallery.scheduled(self.project, self.site, False)
        self.assertFalse(out.exists())

    def test_equipment_only_publishes_valid_choices_for_one_mesh(self):
        folder = self.release("one")
        data = gallery.verified(folder, self.project)
        source, entry = self.approve_motion(data)
        slot = dict(id="cape", label="Cape", options=[dict(id="red", label="Red", parts=[0]),
                                                      dict(id="none", label="None", parts=[])])
        entry["gear"] = dict(slots=[slot], disarmed=["cape"])
        fit.save(self.project/"viewer-motion.json", {source:entry})
        motion = gallery.motion(self.project, {source:None}, "one", lambda *args: "model")
        self.assertEqual(motion["gear"], entry["gear"])
        doc = gallery.check_motion(animated_triangle())
        for parts in ([True], [-1], [1], [0,0], ["0"]):
            slot["options"][0]["parts"] = parts
            with self.assertRaises(ValueError):
                gallery.check_gear(entry["gear"], doc)
        slot["options"][0]["parts"] = [0]
        for invalid in [dict(label="</script>"), dict(id="bad.name"), dict(options=[])]:
            with self.assertRaises(ValueError):
                gallery.check_gear(dict(slots=[{**slot,**invalid}],disarmed=["cape"]), doc)
        with self.assertRaises(ValueError):
            gallery.check_gear(dict(slots=[slot,dict(slot,id="other")],disarmed=["cape"]), doc)

    def test_motion_offline_and_hosted_use_identical_approved_bytes(self):
        folder = self.release("one")
        data = gallery.verified(folder, self.project)
        _, entry = self.approve_motion(data)
        gallery.finish(folder, self.project, data)
        page = (folder/"viewer.html").read_text(encoding="utf-8")
        self.assertLess(page.index('<script id="motionSource" type="text/plain">'), page.index("window.gallery="))
        local, _ = json.JSONDecoder().raw_decode(page.split("window.gallery=",1)[1])
        motion = local["models"][0]["motion"]
        self.assertEqual(motion["strides"], entry["strides"])
        kind, encoded = motion["src"].split(",", 1)
        self.assertEqual(kind, "data:model/gltf-binary;base64")
        raw = base64.b64decode(encoded, validate=True)
        self.assertEqual(raw, (self.project/entry["file"]).read_bytes())
        gallery.scheduled(self.project, self.site, False)
        item, = fit.read(self.catalog)["models"]
        expected = "models/one/motion.glb?v=" + entry["sha256"][:16]
        self.assertEqual(item["motion"], dict(src=expected, strides=entry["strides"]))
        dist = self.catalog.parent
        self.assertEqual((dist/"models/one/motion.glb").read_bytes(), raw)
        self.assertEqual(fit.sha(dist/"motion.js"), fit.sha(gallery.TEMPLATE/"motion.js"))
        self.assertFalse((dist/"runtime").exists())
        self.assertEqual(set(p.name for p in dist.iterdir()),
                         {"motion.js", "models", "viewer.css", "viewer.js", "index.html", "catalog.json"})
        for private in (entry["file"], entry["sha256"], "viewer-motion.json"):
            self.assertNotIn(private, page)
            self.assertNotIn(private, self.catalog.read_text())
        gallery.scheduled(self.project, self.site, True)
        self.assertFalse(fit.read(gallery.queue_path(self.project)))

    def test_motion_requires_exact_art_model_and_no_alias(self):
        folder, other = self.release("one"), self.release("two")
        data = gallery.verified(folder, self.project)
        _, entry = self.approve_motion(data)
        gallery.publish_files(self.site, [folder], self.project)
        other_item, = gallery.publish_files(self.site, [other], self.project)
        self.assertNotIn("motion", other_item)
        self.assertIn("motion", fit.read(self.catalog)["models"][0])
        self.assertTrue((self.catalog.parent/"motion.js").is_file())
        other_data = gallery.verified(other, self.project)
        self.assertNotIn("motion", gallery.model(other_data, lambda *args: "", "one", project=self.project))
        fit.save(self.project/"viewer-motion.json", {"0"*64:entry})
        item, = gallery.publish_files(self.site, [folder], self.project)
        self.assertNotIn("motion", item)
        self.assertFalse((self.catalog.parent/"motion.js").exists())
        self.assertFalse(list(self.catalog.parent.rglob("*.glb")))
        gallery.finish(folder, self.project, data, local_only=True)
        self.assertNotIn('<script id="motionSource"', (folder/"viewer.html").read_text(encoding="utf-8"))

    def test_bad_motion_settings_leave_previous_release_intact(self):
        folder = self.release("one")
        data = gallery.verified(folder, self.project)
        source, entry = self.approve_motion(data)
        gallery.publish_files(self.site, [folder], self.project)
        before = self.catalog.read_bytes()
        invalid = [dict(sha256="0"*64), dict(secret="private"), dict(file="/outside.glb"),
                   dict(file="../outside.glb"), dict(file="https://example.org/a.glb"),
                   dict(file="C:/secret.glb"), dict(file="other.glb"), dict(strides={})]
        invalid.extend(dict(strides=dict(entry["strides"], Walk=v)) for v in (False, 0, -1, "1", 1e309))
        for override in invalid:
            with self.subTest(override=override):
                (self.project/"viewer-motion.json").write_text(json.dumps({source:dict(entry, **override)}))
                with self.assertRaises(ValueError):
                    gallery.publish_files(self.site, [folder], self.project)
                self.assertEqual(before, self.catalog.read_bytes())
                self.assertEqual(fit.sha(self.catalog.parent/"models/one/motion.glb"), entry["sha256"])

    def test_reject_unusable_or_nonportable_glbs_even_when_hash_matches(self):
        folder = self.release("one")
        data = gallery.verified(folder, self.project)
        for raw in (b"glTF", animated_triangle()[:-1], animated_triangle(metadata=True),
                    animated_triangle(seconds=(0,1,1)), animated_triangle(heights=(0,0,0)),
                    animated_triangle(heights=(0,.1,.2)), animated_triangle(heights=(0,float("nan"),0)),
                    animated_triangle(lambda d: d["buffers"][0].update(uri="https://example.org/buffer")),
                    animated_triangle(lambda d: d["images"][0].update(uri="file:///private.png")),
                    animated_triangle(lambda d: d["asset"].update(generator="private")),
                    animated_triangle(lambda d: d["nodes"][0].update(extras=dict(secret="private"))),
                    animated_triangle(lambda d: d["nodes"][0].update(name="D:/private")),
                    animated_triangle(lambda d: d.update(extensions={})),
                    animated_triangle(lambda d: d["animations"].pop()),
                    animated_triangle(lambda d: d["animations"][1].update(name="Walk")),
                    animated_triangle(lambda d: d["animations"][0].update(channels=[])),
                    animated_triangle(lambda d: d["nodes"][0].pop("skin")),
                    animated_triangle(lambda d: d["accessors"][1].update(bufferView=99))):
            self.approve_motion(data, raw)
            with self.assertRaises(ValueError):
                gallery.finish(folder, self.project, data)
            self.assertFalse((folder/"viewer.html").exists())
            self.assertFalse(gallery.queue_path(self.project).exists())


if __name__ == "__main__":
    unittest.main()
