export class HomePage {
  open() {
    this.navSvc.goToInternalPage("VisitsPage", { id: 1 });
    this.modalCtrl.create("CouriersSelectPage", {});
    this.navSvc.goToInternalPage("NearPage");
    this.navSvc.goToInternalPage("TiePage");
    this.navSvc.goToInternalPage("BasePage");
    this.navSvc.goToInternalPage("EncountersService");
    this.navSvc.goToInternalPage("visitsPage");
    this.navSvc.goToInternalPage("Visits Page");
    this.navSvc.goToOther("x", "VisitsPage");
    const name = "VisitsPage";
    this.navSvc.goToInternalPage(name);
  }
  info() {
    logger.info("VisitsPage");
  }
}
