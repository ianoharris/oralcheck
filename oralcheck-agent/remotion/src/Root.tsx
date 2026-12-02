import { Composition } from "remotion";
import { PouchGums } from "./PouchGums";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition id="PouchGums" component={PouchGums} durationInFrames={825} fps={30} width={1080} height={1920} />
    </>
  );
};
