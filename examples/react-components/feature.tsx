import { ResponsiveView } from './ResponsiveView'; import { NewNoteMobile } from './NewNote.mobile';
export default function NewNoteFeature(props) { return <ResponsiveView mobile={NewNoteMobile} tablet={NewNoteMobile} props={props} />; }
