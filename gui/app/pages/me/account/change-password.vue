<script setup lang="ts">
import { OctagonAlert, KeyRound } from "@lucide/vue";
import type { FetchError } from "ofetch";

const { loggedIn } = useAuth({ fallbackRoute: "/me/account" });
const { $toast } = useNuxtApp();
const { data: me } = useMeQuery();
const { goBack } = useNavigation();

definePageMeta({
	layout: "me",
	appBack: true,
});


// fields
const email = computed(() => me.value?.email ?? "");
const capToken = ref("");
const capResetSignal = ref(0);
const website = ref("");

const {
	askPasswordReset,
	isLoading: resetIsLoading,
	status: resetStatus,
} = useAskPasswordReset(email, capToken);

function mapErrorToToast(err: FetchError | null): void {
	const code = err?.status;
	if (code === 400) {
		$toast.error("Captcha invalide, veuillez réessayer.");
	} else if (code === 422) {
		$toast.error("Champs invalides.");
	} else if (code === 429) {
		$toast.error("Trop d'envois. Réessayez dans quelques minutes.");
	} else if (typeof code === "number" && code >= 500) {
		$toast.error("Erreur serveur. Réessayez plus tard.");
	} else {
		$toast.error("Problème de connexion. Vérifiez votre réseau.");
	}
}

const valid = computed<boolean>(
	() =>
		capToken.value !== "" &&
		website.value === "" &&
		unref(resetStatus) !== "success",
);

async function requestPasswordReset() {
	if (!unref(valid)) return;

	try {
		await askPasswordReset();
		$toast.success("Email de réinitialisation envoyé");
    setTimeout(goBack, 3000);
	} catch (err) {
		mapErrorToToast(err as FetchError);
		capResetSignal.value += 1;
	}
}
</script>

<template>
  <AppPage
    with-header
    :max-width="600"
  >
    <!-- Header bar (mobile only) -->
    <template #mobile-header-bar>
      <AppBack />
      <h1>Modifier mon mot de passe</h1>
    </template>

    <!-- Header (desktop only) -->
    <template #desktop>
      <AppHeaderDesktop>
        <template #buttons-left>
          <AppBack />
        </template>
      </AppHeaderDesktop>
    </template>

    <!-- Main content -->
    <main>
      <Panel>

        <!-- Banner -->
        <PanelBanner :icon="KeyRound">
          Pour modifier votre mot de passe, cliquer sur le bouton <i>Demander</i>. Vous recevrez un email pour le modifier.
        </PanelBanner>

        <section>

          <Honeypot v-model="website" />

          <CapWidget
            v-model="capToken"
            :reset-signal="capResetSignal"
            :disabled="resetIsLoading"
          />

          <TextButton
            size="large"
            color="primary"
            :loading="resetIsLoading"
  					:disabled="!valid"
            @click="requestPasswordReset"
          >
            Demander
          </TextButton>

        </section>

      </Panel>
    </main>
  </AppPage>
</template>

<style scoped lang="scss">

.CapWidget {
  margin-bottom: 1rem;
}

</style>
