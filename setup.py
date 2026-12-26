import os
import shlex
import shutil
import subprocess
import sys
import sysconfig
import tempfile
from pathlib import Path

from setuptools import Extension, setup
from setuptools.command.build_ext import build_ext

if sys.implementation.name != "cpython":
    raise RuntimeError("JetJSON requires CPython")


class ProfiledBuild(build_ext):
    """Build and train an instrumented extension before the final GCC pass."""

    def build_extension(self, ext):
        self.force = self.compiler.force = True
        Path(self.build_temp).mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=Path(self.build_temp).resolve()) as profile:
            compile_args, link_args = ext.extra_compile_args, ext.extra_link_args
            generate = f"-fprofile-generate={profile}"
            ext.extra_compile_args = [*compile_args, generate]
            ext.extra_link_args = [*link_args, generate]
            super().build_extension(ext)
            binary = Path(self.get_ext_fullpath(ext.name)).resolve()
            subprocess.run([sys.executable, "tools/train.py", str(binary)], check=True)
            ext.extra_compile_args = [
                *compile_args,
                f"-fprofile-use={profile}",
                "-fprofile-correction",
                "-Werror=missing-profile",
            ]
            ext.extra_link_args = link_args
            super().build_extension(ext)


# Some standalone CPython builds record a compiler that's not on the host.
if os.name != "nt" and "CC" not in os.environ:
    compiler = shlex.split(sysconfig.get_config_var("CC") or "cc")[0]
    if not shutil.which(compiler) and shutil.which("cc"):
        os.environ["CC"] = "cc"

# On Windows, the free-threaded interpreter requires this explicit define.
macros = [("Py_GIL_DISABLED", "1")] if sysconfig.get_config_var("Py_GIL_DISABLED") else []
flags = ["/O2", "/std:c11"] if os.name == "nt" else ["-O3", "-std=c11", "-fno-strict-aliasing"]
setup(
    cmdclass={"build_ext": ProfiledBuild} if os.getenv("JETJSON_PGO") == "1" else {},
    ext_modules=[
        Extension(
            "jetjson._core",
            sources=["src/jetjson/decode.c"],
            depends=sorted(str(p) for p in Path("src/jetjson").glob("*.h")),
            extra_compile_args=flags,
            define_macros=macros,
        )
    ],
)
