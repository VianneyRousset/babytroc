<script setup lang="ts">
import {
	HeartMinus,
	HeartPlus,
	Pencil,
	ShieldAlert,
	Trash,
	X,
} from "lucide-vue-next";

definePageMeta({
	layout: "explore",
});

// get item ID from route
const route = useRoute();
const itemId = Number.parseInt(route.params.item_id as string, 10); // TODO avoid this hack
const { currentTab } = useTab();

// goto tab main page if invalid itemId
if (Number.isNaN(itemId)) navigateTo(`/${currentTab}`);

// query item
const { item, isLoading } = useItem({ itemId });

// auth
const { loggedIn } = useAuth();

const editMode = ref(false);

const device = useDevice();

const { goBack } = useNavigation();
const deleteItemPopup = ref(false);
const reportDialogOpen = ref(false);

// report
const { mutateAsync: reportItem } = useReportItemMutation(itemId);

const { $toast } = useNuxtApp();
const { mutateAsync: updateItem, isLoading: updateItemIsLoading } =
	useUpdateItemMutation(itemId);
const { mutateAsync: deleteItem, isLoading: deleteItemIsLoading } =
	useDeleteItemMutation(itemId);

// save
const { save, unsave } = useItemSave({ itemId });

async function submitUpdateItem(data: ItemFormData) {
	const { cap_token, website, ...item_update } = data;
	await updateItem(item_update).catch((err) => {
		$toast.error("Échec de la modification de l'objet");
		throw err;
	});
	editMode.value = false;
}

async function submitDeleteItem() {
	await deleteItem().catch((err) => {
		$toast.error("Échec de la suppression de l'objet");
		throw err;
	});
	return goBack();
}

async function submitSave() {
	await save().catch((err) => {
		$toast.error("Échec de l'enregistrement de l'objet");
		throw err;
	});
	$toast.success("Objet enregistré dans vos favorits", {
		icon: () => h(HeartPlus),
	});
}

async function submitUnsave() {
	await unsave().catch((err) => {
		$toast.error("Échec de l'oubli de l'objet");
		throw err;
	});
	$toast.success("Objet enlevé de vos favorits", {
		icon: () => h(HeartMinus),
	});
}
</script>

<template>
  <AppPage
    with-header
    :max-width="1000"
  >
    <!-- Header bar (mobile only) -->
    <template #mobile-header-bar>
      <AppBack />
      <h1 :title="item?.name">
        {{ item?.name }}
      </h1>

      <!-- Dropdown menu -->
      <DropdownMenu v-if="loggedIn === true && item">
        <DropdownItem
          v-if="!item.saved"
          :icon="HeartPlus"
          @click="submitSave"
        >
          Enregistrer
        </DropdownItem>
        <DropdownItem
          v-else
          :icon="HeartMinus"
          @click="submitUnsave"
        >
          Oublier
        </DropdownItem>
        <DropdownItem
          v-if="item.owned"
          :icon="Trash"
          red
          @click="() => (deleteItemPopup = true)"
        >
          Supprimer
        </DropdownItem>
        <DropdownItem
          v-if="!item.owned"
          :icon="ShieldAlert"
          red
          @click="reportDialogOpen = true"
        >
          Signaler
        </DropdownItem>
      </DropdownMenu>
    </template>

    <!-- Mobile page -->
    <template #mobile>
      <main>
        <WithLoading :loading="!item && isLoading">
          <!-- View -->
          <Panel v-if="item && !editMode">
            <ItemImagesGallery :item="item" />
            <div class="name-description">
              <h1>{{ item.name }}</h1>
              <ItemCategories :slugs="item.category_slugs ?? []" />
              <p class="description">
                {{ item.description }}
              </p>
            </div>
            <ItemInfoBox :item="item" />
            <ItemOwner
              v-if="!item.owned"
              :item="item"
              :target="userId => `/explore/user/${userId}`"
            />
            <h2>Informations</h2>
            <ItemMinitable
              v-if="device.isMobile"
              :item="item"
            />
            <ItemRegionsMap :item="item" />
            <ItemRequestButton
              v-if="!item.owned"
              :item="item"
            />
          </Panel>

          <!-- Edit -->
          <Panel
            v-else-if="editMode"
            :max-width="600"
          >
            <ItemEditionForm
              :item="item"
              :is-loading="updateItemIsLoading"
              @submit="submitUpdateItem"
              :captcha="false"
            />
          </Panel>
        </WithLoading>
      </main>
    </template>

    <!-- Desktop page -->
    <template #desktop>
      <AppHeaderDesktop>
        <template #buttons-left>
          <AppBack v-if="!editMode" />
          <IconButton
            v-else
            :icon="X"
            @click="() => (editMode = false)"
          />
        </template>

        <template #buttons-right>
          <DropdownMenu v-if="loggedIn === true && item && !editMode">
            <DropdownItem
              v-if="!item.saved"
              :icon="HeartPlus"
              @click="submitSave"
            >
              Enregistrer
            </DropdownItem>
            <DropdownItem
              v-else
              :icon="HeartMinus"
              @click="submitUnsave"
            >
              Oublier
            </DropdownItem>
            <DropdownItem
              v-if="item.owned"
              :icon="Pencil"
              @click="() => (editMode = true)"
            >
              Modifier
            </DropdownItem>
            <DropdownItem
              v-if="item.owned"
              :icon="Trash"
              red
              @click="() => (deleteItemPopup = true)"
            >
              Supprimer
            </DropdownItem>
            <DropdownItem
              v-if="!item.owned"
              :icon="ShieldAlert"
              red
              @click="reportDialogOpen = true"
            >
              Signaler
            </DropdownItem>
          </DropdownMenu>
        </template>
      </AppHeaderDesktop>
      <main>
        <!-- View -->
        <WithLoading :loading="!item && isLoading">
          <Panel
            v-if="item && !editMode"
            class="desktop"
          >
            <ItemImagesGallery
              :item="item"
              wide
            />
            <section
              class="h golden-left info-section"
            >
              <div class="name-description">
                <h1>{{ item.name }}</h1>
                <ItemCategories :slugs="item.category_slugs ?? []" />
                <p>{{ item.description }}</p>
                <ItemAge
                  :item="item"
                  :lowercase="true"
                  prefix="Convient à des enfants "
                />
              </div>
              <div class="v">
                <ItemInfoBox :item="item" />
                <ItemOwner
                  v-if="!item.owned"
                  :item="item"
                  :chevron="true"
                  :target="userId => `/explore/user/${userId}`"
                />
                <ItemRequestButton
                  v-if="!item.owned"
                  :item="item"
                />
              </div>
            </section>
            <section>
              <h2>Régions</h2>
              <div class="h golden-left">
                <ItemRegionsList :item="item" />
                <ItemRegionsMap :item="item" />
              </div>
            </section>
          </Panel>

          <!-- Edit -->
          <Panel
            v-else-if="editMode"
            :max-width="600"
          >
            <ItemEditionForm
              :item="item"
              :is-loading="updateItemIsLoading"
              @submit="submitUpdateItem"
            />
          </Panel>
        </WithLoading>
      </main>
    </template>

    <!-- Delete item popup -->
    <PopupOverlay v-model="deleteItemPopup">
      <Trash
        :size="128"
        :stroke-width="1"
      />
      <div>Êtes-vous sûr de supprimer l'objet <b>{{ item?.name }}</b> ? Cette opération est irréversible.</div>
      <template #actions>
        <TextButton
          aspect="flat"
          size="large"
          color="red"
          :loading="deleteItemIsLoading"
          @click="submitDeleteItem"
        >
          Supprimer
        </TextButton>
        <TextButton
          aspect="outline"
          size="large"
          color="neutral"
          @click="deleteItemPopup = false"
        >
          Annuler
        </TextButton>
      </template>
    </PopupOverlay>

    <!-- Report dialog -->
    <ReportDialog
      v-model="reportDialogOpen"
      :submit="reportItem"
      :context="{item_id: itemId}"
    />
  </AppPage>
</template>

<style scoped lang="scss">
:deep(.Panel.desktop .content) {
  gap: $space-8;

  .name-description {
    h1 {
      color: $primary-700;
      margin-bottom: 0.3em;
      font-size: 1.75rem;
      letter-spacing: -0.02em;
    }

    p {
      color: $text-secondary;
      line-height: 1.5;
    }
  }

  .info-section {
    gap: $space-8;
  }

  section {
    font-size: clamp(0.6em, 2vw, 1em);

    h2 {
      font-family: "Plus Jakarta Sans", sans-serif;
      font-size: 1.25rem;
      font-weight: 600;
      letter-spacing: -0.01em;
    }

    .ItemAge {
      color: $text-tertiary;
      font-style: italic;
    }

    .ItemRegionsList {
      font-size: clamp(0.6em, 1.4vw, 0.8em);
      padding: $space-8 0;
    }
  }
}

.LoadingAnimation {
  width: 100%;
  height: 10em;
}

.name-description {
  .description {
    color: $text-secondary;
    line-height: 1.5;
  }
}
</style>
