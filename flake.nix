{
  description = "Puzzle Press · printable puzzles and solvers in Blood";
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { nixpkgs, ... }:
    let
      version = "0.0.26";
      releases = {
        aarch64-darwin = {
          platform = "macos-arm64";
          sha256 = "d057a989731a975d68da322a5cee546b72dff5a0553ae9a7df0bf3cdbe2bf028";
        };
        x86_64-linux = {
          platform = "linux-x86_64";
          sha256 = "48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6";
        };
      };
      forSystems = nixpkgs.lib.genAttrs (builtins.attrNames releases);
      tools = system:
        let pkgs = nixpkgs.legacyPackages.${system}; in
        [ pkgs.gitMinimal pkgs.curl ] ++
          # Blood needs the native linker and libc. Skip the extra profiling tools.
          pkgs.lib.optionals pkgs.stdenv.hostPlatform.isLinux [
            pkgs.llvmPackages.clangNoCompilerRtWithLibc pkgs.lld
          ];
    in {
      toolPaths = forSystems (system: map (p: p.outPath) (tools system));
      devShells = forSystems (system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
          inherit (releases.${system}) platform sha256;
          name = "blood-${version}-${platform}";
          # Blood ships prebuilt with its standard library alongside the compiler.
          archive = builtins.fetchurl {
            url = "https://github.com/anomalyco/blood/releases/download/v${version}/${name}.tar.gz";
            inherit sha256;
          };
        in {
          default = pkgs.mkShellNoCC {
            packages = tools system;
            shellHook = ''
              cache="''${XDG_CACHE_HOME:-$HOME/.cache}/puzzle-press"
              compiler="$cache/${name}-${builtins.substring 0 12 sha256}"
              if [ ! -x "$compiler/blood" ]; then
                mkdir -p "$cache"
                stage=$(mktemp -d "$cache/.toolchain.XXXXXX") || exit 1
                tar -xzf '${archive}' -C "$stage" && mv -T "$stage" "$compiler" || exit 1
              fi
              export PATH="$compiler:$PATH"
              export BLOOD_DB="''${BLOOD_DB:-$cache/blood-${version}}"
              ${if pkgs.stdenv.hostPlatform.isDarwin then ''
                # Let Blood's native linker discover the Xcode SDK.
                unset SDKROOT DEVELOPER_DIR NIX_CFLAGS_COMPILE NIX_LDFLAGS
              '' else ''
                # Use the compiler wrapper's loader and matching libc.
                export BLOOD_CC="$(command -v clang)" BLOOD_DIRECT_LD=0
              ''}
            '';
          };
        });
    };
}
