import { useContext, useEffect, useRef } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import { AuthContext } from "../../context/AuthContext.jsx";

export default function OAuthSuccess() {
  const [searchParams] = useSearchParams();
  const { setToken, fetchUserInfo, baseUrl } = useContext(AuthContext);
  const navigate = useNavigate();
  const hasRun = useRef(false);
  useEffect(() => {
    if (hasRun.current) return;
    hasRun.current = true;

    const code = searchParams.get("code");
    const state = searchParams.get("state");

    if (!code || !state) {
      navigate("/signin");
      return;
    }

    fetch(`${baseUrl}/auth/google/finalize/`, {
      method: "POST",
      credentials: "include",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ code, state }),
    })
      .then((res) => res.json())
      .then((data) => {
        if (data.token) {
          localStorage.setItem("token", data.token);
          setToken(data.token);
          fetchUserInfo();
          navigate("/");
        } else {
          navigate("/signin");
        }
      })
      .catch(() => navigate("/signin"));
  }, [searchParams, baseUrl, fetchUserInfo, navigate, setToken]);

  return (
    <div style={{ textAlign: "center", marginTop: "2rem" }}>
      <h2>Logging you in via Google...</h2>
      <p>Please wait...</p>
    </div>
  );
}
