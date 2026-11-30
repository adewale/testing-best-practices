const React = require("react");
const { createFileRoute } = require("@tanstack/react-router");
const tabContext = React.createContext(null);
const element = React.createElement;

function Tabs({ value, onValueChange, children }) {
  return element(tabContext.Provider, { value: { value, onValueChange } }, children);
}
function TabsTrigger({ value, children }) {
  const tab = React.useContext(tabContext);
  return element("button", { type: "button", onClick: () => tab.onValueChange(value) }, children);
}
function TabsContent({ value, children }) {
  return React.useContext(tabContext).value === value ? children : null;
}
function Link({ to, children }) {
  return element("a", { href: to }, children);
}
const empty = () => null;
module.exports = {
  createFileRoute, Link, Tabs, TabsContent, TabsTrigger, TabsList: "div",
  Button: "button", useSession: () => ({ data: {}, isPending: false }),
  useNavigate: () => () => { throw Error("Unexpected navigation"); },
  CompanyForm: empty, PRStatus: empty, SVGUploader: empty, seo: () => [],
  ArrowLeft: empty, BookOpen: empty, Code: empty, Copy: empty, Eye: empty,
  FormInput: empty, GithubIcon: empty, Globe: empty, MessageCircle: empty,
  Avatar: empty, AvatarFallback: empty, AvatarImage: empty
};
