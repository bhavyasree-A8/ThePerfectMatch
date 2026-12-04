import { AppShell } from "@/components/AppShell";
import { ProfileWorkspace } from "@/components/ProfileWorkspace";
import { ProtectedGate } from "@/components/ProtectedGate";

export default function ProfilePage() {
  return (
    <AppShell>
      <ProtectedGate
        title="Sign in to access your profile"
        description="Your uploaded resumes and candidate profile are private to your account."
      >
        <ProfileWorkspace />
      </ProtectedGate>
    </AppShell>
  );
}
