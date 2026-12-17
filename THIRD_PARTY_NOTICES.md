# Third-party notices and sources

Original contributions use MIT. Keep all included copyright and permission notices with redistributed material. Two portable adaptations were edited for host independence.

## Included MIT guides

- [animation-vocabulary](https://github.com/emilkowalski/skills/tree/8191efe18fc813cc77854c0b7dc10960d18130fa/skills/animation-vocabulary) · MIT guide · [complete notice](.agents/skills/animation-vocabulary/references/upstream.txt)
- [diagnosing-bugs](https://github.com/mattpocock/skills/tree/de544d8daf3a6da0c6e55fee8b0c136bef0b1b8e/skills/engineering/diagnosing-bugs) · MIT adaptation · [complete notice](.agents/skills/diagnosing-bugs/references/upstream.txt)
- [documentation-and-adrs](https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488/skills/documentation-and-adrs) · MIT guide · [complete notice](.agents/skills/documentation-and-adrs/references/upstream.txt)
- [ponytail](https://github.com/DietrichGebert/ponytail/tree/14f133a35df6c6e629faaec19135c0aa79d05665/skills/ponytail) · MIT adaptation · [complete notice](.agents/skills/ponytail/references/upstream.txt)
- [socratic-tutor](https://github.com/janestreet/agent_skills/tree/45a7e47ad18b692e0df94df5619bc38b482f3d51/socratic-tutor) · MIT guide · [complete notice](.agents/skills/socratic-tutor/references/upstream.txt)
- [verification-before-completion](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/verification-before-completion) · MIT guide · [complete notice](.agents/skills/verification-before-completion/references/upstream.txt)

## External software and methods

The following three MIT source subsets are included under integrations. Retain their notices alongside the code. The table below links to the exact revisions.

- Agent Reach public adapter modules · Agent Eyes · [MIT](integrations/agent-reach/upstream/LICENSE)
- Anatomy projection library · Ryan · [MIT](integrations/anatomy/upstream/LICENSE)
- Lemo-Opuscar core/render modules only · SecondFirst Pty Ltd, trading as LemoLab · [MIT](integrations/lemo-opuscar/upstream/LICENSE-MIT.txt). The wrapper modifies a temporary copy to restrict browser requests. Upstream Markdown, demos, music and other assets are excluded.

The runtime is downloaded separately. The Guizang template and resulting derivative decks are outside the NEIN MIT grant. Review [AGPL v3](https://opensource.org/license/agpl-3.0) and preserve source, modification notices and applicable license terms before sharing or hosting modified decks. Pandoc runs as a separate executable. Archify is installed in its own directory. See the [wheel locks](integrations/python-tools/locks) for third-party dependency versions, URLs and SHA-256 digests. Video dependencies use [pinned distributions](integrations/lemo-opuscar/dependencies.json) of [Playwright Core](https://github.com/microsoft/playwright/blob/main/LICENSE) and [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg). The FFmpeg binary carries its own [build-dependent terms](https://ffmpeg.org/legal.html). Do not bundle runtime files with a release of the MIT source.

| Guide | Project at reviewed revision | Upstream terms |
|---|---|---|
| agent-reach | [Agent-Reach](https://github.com/Panniantong/Agent-Reach/tree/8d9ecc1f5521fe7d223cde782aaa4005695e2671) | [MIT](https://github.com/Panniantong/Agent-Reach/blob/8d9ecc1f5521fe7d223cde782aaa4005695e2671/LICENSE) |
| anatomy | [anatomy](https://github.com/wheresryan22/anatomy/tree/1482e8469b0a9e0d8cc18ea2740a01423d29ae80) | [MIT](https://github.com/wheresryan22/anatomy/blob/1482e8469b0a9e0d8cc18ea2740a01423d29ae80/LICENSE) |
| archify-local | [archify](https://github.com/tt-a1i/archify/tree/0533457447cf40c351ac2a1744ab642053b88a01) | [Apache-2.0](https://github.com/tt-a1i/archify/blob/0533457447cf40c351ac2a1744ab642053b88a01/LICENSE) |
| guizang-ppt-local | [guizang-ppt-skill](https://github.com/op7418/guizang-ppt-skill/tree/93d21bf4a73a851907a6eb00acbf30618236667a) | [AGPL-3.0](https://github.com/op7418/guizang-ppt-skill/blob/93d21bf4a73a851907a6eb00acbf30618236667a/LICENSE) |
| last30days | [Method reference](https://github.com/mvanhorn/last30days-skill/tree/736e2ea715d52645f14542f448980166d49d5a05) | [MIT](https://github.com/mvanhorn/last30days-skill/blob/736e2ea715d52645f14542f448980166d49d5a05/LICENSE), reference only |
| lemo-opuscar | [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar/tree/439b98af08b04400f8fd8a8dd19cd773c0c96532) | [Mixed licenses](https://github.com/lemomo-ai/lemo-opuscar/blob/439b98af08b04400f8fd8a8dd19cd773c0c96532/LICENSE) |
| librosa-audio-analysis | [librosa](https://github.com/librosa/librosa/tree/684ed31e256f7584154687fbb03f40cd1ae7a996) | [ISC](https://github.com/librosa/librosa/blob/684ed31e256f7584154687fbb03f40cd1ae7a996/LICENSE.md) |
| markitdown-local | [markitdown](https://github.com/microsoft/markitdown/tree/06dd724d5ea980f03a25de87a02f5d25c68addd3) | [MIT](https://github.com/microsoft/markitdown/blob/06dd724d5ea980f03a25de87a02f5d25c68addd3/LICENSE) |
| pandoc-local | [pandoc](https://github.com/jgm/pandoc/tree/b1cce4404b8c66bebe391a4e341204e1255bb039) | [GPL-2.0-or-later](https://github.com/jgm/pandoc/blob/b1cce4404b8c66bebe391a4e341204e1255bb039/COPYING.md) |
| planning-with-files | [Method reference](https://github.com/OthmanAdi/planning-with-files/tree/5ccd672eb06a2cfd339b477bbf65803029127c42) | [MIT](https://github.com/OthmanAdi/planning-with-files/blob/5ccd672eb06a2cfd339b477bbf65803029127c42/LICENSE), reference only |
| pyzotero-local | [pyzotero](https://github.com/urschrei/pyzotero/tree/77f9d6b7e7d3e1e8a9f18b9d2640cea8298f8dc5) | [BlueOak-1.0.0](https://github.com/urschrei/pyzotero/blob/77f9d6b7e7d3e1e8a9f18b9d2640cea8298f8dc5/LICENSE.md) |
