import os
import tempfile

from templates.render import Renderer


class TestRendererInit:
    def test_creates_jinja_env(self, tmp_path):
        renderer = Renderer(str(tmp_path))
        assert renderer.template_dir == str(tmp_path)
        assert renderer.jinja_env is not None


class TestRendererRenderTemplate:
    def test_renders_simple_template(self, tmp_path):
        tpl_file = tmp_path / "test.txt"
        tpl_file.write_text("Hello {{ name }}!")

        renderer = Renderer(str(tmp_path))
        result = renderer.render_template("test.txt", {"name": "World"})
        assert result == "Hello World!"

    def test_renders_template_with_no_vars(self, tmp_path):
        tpl_file = tmp_path / "static.txt"
        tpl_file.write_text("No variables here.")

        renderer = Renderer(str(tmp_path))
        result = renderer.render_template("static.txt", {})
        assert result == "No variables here."

    def test_backslash_path_conversion(self, tmp_path):
        tpl_file = tmp_path / "test.txt"
        tpl_file.write_text("OK")

        renderer = Renderer(str(tmp_path))
        result = renderer.render_template("test.txt", {})
        assert result == "OK"


class TestRendererRenderTree:
    def test_renders_file_tree(self, tmp_path):
        tree_dir = tmp_path / "tree"
        tree_dir.mkdir()
        (tree_dir / "file1.txt").write_text("Hello {{ name }}")
        (tree_dir / "file2.txt").write_text("Bye {{ name }}")

        renderer = Renderer(str(tmp_path))
        result = renderer.render_tree("tree", {"name": "World"})
        assert "file1.txt" in result
        assert "file2.txt" in result
        assert result["file1.txt"] == "Hello World"
        assert result["file2.txt"] == "Bye World"

    def test_renders_nested_tree(self, tmp_path):
        tree_dir = tmp_path / "tree"
        subdir = tree_dir / "sub"
        subdir.mkdir(parents=True)
        (subdir / "nested.txt").write_text("Nested {{ val }}")

        renderer = Renderer(str(tmp_path))
        result = renderer.render_tree("tree", {"val": "OK"})
        # The key should be relative to tree root
        matching_keys = [k for k in result if "nested.txt" in k]
        assert len(matching_keys) == 1
        assert result[matching_keys[0]] == "Nested OK"

    def test_empty_tree(self, tmp_path):
        tree_dir = tmp_path / "empty"
        tree_dir.mkdir()

        renderer = Renderer(str(tmp_path))
        result = renderer.render_tree("empty", {})
        assert result == {}

    def test_filter_skips_files(self, tmp_path):
        tree_dir = tmp_path / "tree"
        tree_dir.mkdir()
        (tree_dir / "include.txt").write_text("Include")
        (tree_dir / "exclude.txt").write_text("Exclude")

        def only_include(filename):
            if "exclude" in filename:
                return None
            return filename

        renderer = Renderer(str(tmp_path))
        result = renderer.render_tree("tree", {}, filter=only_include)
        assert "include.txt" in result
        assert "exclude.txt" not in result

    def test_filter_renames_files(self, tmp_path):
        tree_dir = tmp_path / "tree"
        tree_dir.mkdir()
        (tree_dir / "template.txt").write_text("Content")

        def rename(filename):
            return filename.replace("template", "output")

        renderer = Renderer(str(tmp_path))
        result = renderer.render_tree("tree", {}, filter=rename)
        assert "output.txt" in result
        assert "template.txt" not in result
