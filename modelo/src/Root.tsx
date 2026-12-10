// Composições do projeto (não precisa mexer). "Edicao" = o vídeo final, montado em src/Video.tsx.
// "Edicao-com-guia" = o mesmo vídeo com a área de segurança desenhada (só para conferir; nunca renderize essa).
import React from "react";
import { Composition } from "remotion";
import projeto from "./projeto.json";
import { Video } from "./Video";

type Props = { fps?: number; guia?: boolean };
const quadros = (s: number, fps: number) => Math.max(1, Math.round(s * fps));
const meta = ({ props }: { props: Props }) => {
  const fps = typeof props.fps === "number" ? props.fps : projeto.fps;
  return { fps, durationInFrames: quadros(projeto.duracao, fps) };
};

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Edicao" component={Video} width={1080} height={1920} fps={projeto.fps} durationInFrames={quadros(projeto.duracao, projeto.fps)} defaultProps={{} as Props} calculateMetadata={meta} />
    <Composition id="Edicao-com-guia" component={Video} width={1080} height={1920} fps={projeto.fps} durationInFrames={quadros(projeto.duracao, projeto.fps)} defaultProps={{ guia: true } as Props} calculateMetadata={meta} />
  </>
);
