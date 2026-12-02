import { Composition } from "remotion";
import { PouchGums } from "./PouchGums";
import { RefDiagram } from "./RefDiagram";
import { MouthfulLaunch } from "./MouthfulLaunch";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition id="PouchGums" component={PouchGums} durationInFrames={840} fps={30} width={1080} height={1920} />
      <Composition id="MouthfulLaunch" component={MouthfulLaunch} durationInFrames={690} fps={30} width={1080} height={1920} />
      <Composition id="RefDiagram" component={RefDiagram} durationInFrames={1} fps={30} width={1080} height={1920} defaultProps={{ pouch: true }} />
    </>
  );
};
