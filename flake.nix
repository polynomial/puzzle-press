{
  description = "Puzzle Press · reproducible puzzle plates and solvers";
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  outputs = { nixpkgs, ... }:
    let
      forSystems = nixpkgs.lib.genAttrs [ "aarch64-darwin" "x86_64-linux" ];
      tools = system: let pkgs = nixpkgs.legacyPackages.${system}; in
        [ pkgs.python3 ] ++ pkgs.lib.optionals pkgs.stdenv.hostPlatform.isLinux [ pkgs.clang pkgs.lld ];
    in {
      toolPaths = forSystems (system: map (p: p.outPath) (tools system));
      devShells = forSystems (system: {
        default = nixpkgs.legacyPackages.${system}.mkShellNoCC {
          packages = tools system;
          shellHook = ''export PATH="$PWD/scripts:$PATH"'';
        };
      });
    };
}
