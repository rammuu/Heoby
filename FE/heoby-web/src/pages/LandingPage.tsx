import LandingImage from "../assets/imgs/landing.webp";

export function LandingPage() {
  return (
    <div className="w-screen h-screen overflow-hidden">
      <img src={LandingImage} alt="" className="w-full h-full object-cover object-top" />
    </div>
  );
}
