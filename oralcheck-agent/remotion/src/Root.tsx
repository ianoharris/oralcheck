import { Composition } from "remotion";
import { POUCH_FRAMES, PouchGums } from "./PouchGums";
import { RefDiagram } from "./RefDiagram";
import { MOUTHFUL_FRAMES, MouthfulLaunch } from "./MouthfulLaunch";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition id="PouchGums" component={PouchGums} durationInFrames={POUCH_FRAMES} fps={30} width={1080} height={1920} />
      <Composition id="MouthfulLaunch" component={MouthfulLaunch} durationInFrames={MOUTHFUL_FRAMES} fps={30} width={1080} height={1920} />
      <Composition id="RefDiagram" component={RefDiagram} durationInFrames={1} fps={30} width={1080} height={1920} defaultProps={{ pouch: true }} />
    </>
  );
};
