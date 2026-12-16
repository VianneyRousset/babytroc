<script setup lang="ts">
import { OctagonX, Trash } from "@lucide/vue";
import type { FetchError } from "ofetch";

const { loggedIn } = useAuth({ fallbackRoute: "/me/account" });
const { $toast } = useNuxtApp();
const { goBack } = useNavigation();

definePageMeta({
	layout: "me",
	appBack: true,
});

const understood = ref(false);
const showPopup = ref(false);

const {
	deleteAccount,
	isLoading: deleteIsLoading,
	status: deleteStatus,
} = useDeleteAccount();
const { logout, isLoading: logoutIsLoading } = useLogout();

function mapErrorToToast(err: FetchError | null): void {
	const code = err?.status;
	if (code === 422) {
		$toast.error("Champs invalides.");
	} else if (typeof code === "number" && code >= 500) {
		$toast.error("Erreur serveur. Réessayez plus tard.");
	} else {
		$toast.error("Problème de connexion. Vérifiez votre réseau.");
	}
}

async function requestDeleteAccount() {
	if (!unref(valid)) return;

	try {
		await deleteAccount();
		$toast.success("Compte supprimé");
		await logout();
		setTimeout(goBack, 3000);
	} catch (err) {
		mapErrorToToast(err as FetchError);
	}
}

// active loans
const {
	loans,
	isLoading: loansIsLoading,
	error: loansError,
} = useMeLoans({ active: true });

// active borrowings
const {
	loans: borrowings,
	isLoading: borrowingsIsLoading,
	error: borrowingsError,
} = useMeBorrowings({ active: true });

const valid = computed<boolean>(
	() =>
		unref(deleteStatus) !== "success" &&
		// nothing is loading,
		unref(loansIsLoading) === false &&
		unref(borrowingsIsLoading) === false &&
		unref(deleteIsLoading) === false &&
		unref(logoutIsLoading) === false &&
		// no active loan or borrowing
		unref(loansError) === null &&
		unref(loans).length === 0 &&
		unref(borrowingsError) === null &&
		unref(borrowings).length === 0,
);
</script>

<template>
  <AppPage
    with-header
    :max-width="600"
  >
    <!-- Header bar (mobile only) -->
    <template #mobile-header-bar>
      <AppBack />
      <h1>Supprimer mon compte</h1>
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
        <PanelBanner :icon="Trash">
					<h2>Suppression de compte</h2>
        </PanelBanner>

				<section>
					<p>Nous prenons la protection de vos données très au sérieux. En supprimant votre compte, toutes vos données sont également supprimée:</p>
					<ul>
						<li>Vos informations personnelles (email et nom) seront supprimées.</li>
						<li>La liste de vos objets objets, leur information et leurs photos seront supprimés.</li>
						<li>Tous vos messages échangés.</li>
						<li>Toutes les informations relatives à vos emprunts et à vos prêts.</li>
					</ul>
					<p>Si des signalements nous ont été envoyés concernant vos activités sur Babytroc, les informations liées à ces signalements sont conservée jusqu'à ces dernières soient traitées.</p>
				</section>

        <section>

					<WithLoading :loading="loansIsLoading || borrowingsIsLoading">

			      <SlabList
							v-if="loans.length > 0 || borrowings.length > 0"
							light
						>
							<Slab
								v-if="loans.length > 0"
								wrap
								chevron
								:icon="OctagonX"
								target="/me/loans"
							>
							Vous avez {{ loans.length == 1 ? "un prêt" : "des prêts" }} en cours
							<template #sub>Vous ne pouvez pas supprimer votre compte avant de les avoir terminés.</template>
							</Slab>
							<Slab
								v-if="borrowings.length > 0"
								wrap
								chevron
								:icon="OctagonX"
								target="/me/borrowings"
							>
							Vous avez {{ borrowings.length == 1 ? "un emprunt" : "des emprunts" }} en cours
							<template #sub>Vous ne pouvez pas supprimer votre compte avant de les avoir terminés.</template>
							</Slab>
						</SlabList>
				

					</WithLoading>

          <TextButton
            size="large"
            color="red"
						class="delete"
						:disabled="!valid"
            :loading="deleteIsLoading"
            @click="if (valid) {showPopup = true;}"
          >
            Supprimer mon compte
          </TextButton>

					<PopupOverlay v-model="showPopup">
			      <TriangleExclamationPoint
			        :size="128"
			        :stroke-width="1"
			      />
			      <div>Êtes-vous sûr de supprimer votre compte ? Cette action est <b>irréversible</b>.</div>
				    <div class="checkbox">
				      <input v-model="understood" type="checkbox" id="understood" name="terms-of-use" />
				      <label for="understood">J'ai compris.</label>
				    </div>
			      <template #actions>
			        <TextButton
			          aspect="outline"
			          size="large"
			          @click="showPopup = false"
			        >
								Annuler
							</TextButton>
			        <TextButton
			          aspect="flat"
			          size="large"
			          color="red"
								:disabled="!valid || !understood"
			          :loading="deleteIsLoading"
			          @click="requestDeleteAccount"
			        >
			          Supprimer
			        </TextButton>
						</template>
					</PopupOverlay>

        </section>

      </Panel>
    </main>
  </AppPage>
</template>

<style scoped lang="scss">

.TextButton.delete {
	margin-top: 2rem;
}

ul {
  margin-left: 2rem;
	list-style: disc;
	li {
		padding: 0.2rem 0;
	}
}

.Panel {
  :deep(.content) {
		gap: 2rem;

    section {
      display: flex;
      flex-direction: column;
      gap: $space-2;

      .SlabList {
        background: $bg-surface;
        border-radius: $radius-md;
        box-shadow: $shadow-sm;
        overflow: hidden;
      }
    }
  }
}

.checkbox {

  @include flex-row;
  gap: 1rem;
	align-self: stretch;

  input {
    height: 1.5rem;
    width: 1.5rem;
    background: red;
    cursor: pointer;
  }

}

</style>
